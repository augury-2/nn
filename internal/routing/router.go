// Package routing implements the payment routing engine for selecting providers.
package routing

import (
	"context"
	"fmt"
	"time"

	"github.com/augury-2/nn/internal/domain"
	"github.com/augury-2/nn/internal/provider"
	"github.com/google/uuid"
)

// Router defines the interface for the payment routing engine.
type Router interface {
	// Route selects the best provider for a payment intent based on routing rules.
	Route(ctx context.Context, intent *domain.PaymentIntent, rules []domain.RoutingRule) (*domain.RoutingDecision, error)

	// SelectFallback selects an alternative provider after a failure.
	SelectFallback(ctx context.Context, intent *domain.PaymentIntent, failedProviders []string) (*domain.RoutingDecision, error)
}

// Engine implements the Router interface with rule-based provider selection.
type Engine struct {
	registry *provider.Registry
}

// NewEngine creates a new routing engine.
func NewEngine(registry *provider.Registry) *Engine {
	return &Engine{
		registry: registry,
	}
}

// Route evaluates routing rules and selects the optimal provider for the payment.
func (e *Engine) Route(ctx context.Context, intent *domain.PaymentIntent, rules []domain.RoutingRule) (*domain.RoutingDecision, error) {
	start := time.Now()

	_ = ctx

	// Sort rules by priority (lower number = higher priority)
	sortedRules := sortByPriority(rules)

	// Evaluate each rule in priority order
	for _, rule := range sortedRules {
		if !rule.IsActive {
			continue
		}

		// Check if all conditions match
		if !evaluateConditions(rule.Conditions, intent) {
			continue
		}

		// Select provider based on rule action
		providerID, err := e.selectFromAction(rule.Action)
		if err != nil {
			continue // try next rule
		}

		// Verify provider is available
		p, err := e.registry.Get(providerID)
		if err != nil {
			continue // provider not found, try next rule
		}

		// Check provider health
		health, err := p.HealthCheck(ctx)
		if err != nil || !health.IsHealthy {
			continue // unhealthy provider, try next rule
		}

		return &domain.RoutingDecision{
			ID:              uuid.New(),
			PaymentIntentID: intent.ID,
			RuleID:          rule.ID,
			ProviderID:      providerID,
			Reason:          fmt.Sprintf("matched rule %q (priority %d)", rule.Name, rule.Priority),
			Latency:         time.Since(start),
			CreatedAt:       time.Now().UTC(),
		}, nil
	}

	return nil, domain.ErrRoutingFailed
}

// SelectFallback selects an alternative provider excluding previously failed providers.
func (e *Engine) SelectFallback(ctx context.Context, intent *domain.PaymentIntent, failedProviders []string) (*domain.RoutingDecision, error) {
	start := time.Now()

	failedSet := make(map[string]bool, len(failedProviders))
	for _, fp := range failedProviders {
		failedSet[fp] = true
	}

	// Try all registered providers that have not failed
	for _, p := range e.registry.List() {
		if failedSet[p.Name()] {
			continue
		}

		health, err := p.HealthCheck(ctx)
		if err != nil || !health.IsHealthy {
			continue
		}

		return &domain.RoutingDecision{
			ID:              uuid.New(),
			PaymentIntentID: intent.ID,
			ProviderID:      p.Name(),
			Reason:          "fallback selection after provider failure",
			Latency:         time.Since(start),
			CreatedAt:       time.Now().UTC(),
		}, nil
	}

	return nil, domain.ErrRoutingFailed
}

// selectFromAction selects a provider ID based on the rule action configuration.
func (e *Engine) selectFromAction(action domain.RuleAction) (string, error) {
	switch action.Type {
	case "direct":
		if action.ProviderID == "" {
			return "", fmt.Errorf("direct action missing provider_id")
		}
		return action.ProviderID, nil

	case "weighted":
		return selectWeighted(action.Providers)

	case "priority":
		if len(action.Fallbacks) == 0 {
			return "", fmt.Errorf("priority action missing fallbacks")
		}
		return action.Fallbacks[0], nil

	default:
		return "", fmt.Errorf("unknown action type: %s", action.Type)
	}
}

// sortByPriority returns rules sorted by priority (ascending).
func sortByPriority(rules []domain.RoutingRule) []domain.RoutingRule {
	sorted := make([]domain.RoutingRule, len(rules))
	copy(sorted, rules)

	for i := 0; i < len(sorted)-1; i++ {
		for j := i + 1; j < len(sorted); j++ {
			if sorted[j].Priority < sorted[i].Priority {
				sorted[i], sorted[j] = sorted[j], sorted[i]
			}
		}
	}
	return sorted
}

// selectWeighted selects a provider based on weighted distribution.
// Uses a simple deterministic selection based on total weights.
func selectWeighted(providers []domain.WeightedProvider) (string, error) {
	if len(providers) == 0 {
		return "", fmt.Errorf("no weighted providers configured")
	}

	// Simple selection: pick the highest weight provider
	// In production, this would use randomized weighted selection
	var best domain.WeightedProvider
	for _, p := range providers {
		if p.Weight > best.Weight {
			best = p
		}
	}

	if best.ProviderID == "" {
		return "", fmt.Errorf("no valid provider in weighted list")
	}

	return best.ProviderID, nil
}
