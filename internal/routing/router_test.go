package routing

import (
	"context"
	"testing"

	"github.com/augury-2/nn/internal/domain"
	"github.com/augury-2/nn/internal/provider"
	"github.com/google/uuid"
	"github.com/shopspring/decimal"
)

// mockProvider implements provider.Provider for testing.
type mockProvider struct {
	name      string
	healthy   bool
	countries []string
}

func (m *mockProvider) Name() string { return m.name }
func (m *mockProvider) Authorize(_ context.Context, _ *provider.AuthorizeRequest) (*provider.AuthorizeResponse, error) {
	return nil, nil
}
func (m *mockProvider) Capture(_ context.Context, _ *provider.CaptureRequest) (*provider.CaptureResponse, error) {
	return nil, nil
}
func (m *mockProvider) Refund(_ context.Context, _ *provider.RefundRequest) (*provider.RefundResponse, error) {
	return nil, nil
}
func (m *mockProvider) GetTransaction(_ context.Context, _ string) (*provider.Transaction, error) {
	return nil, nil
}
func (m *mockProvider) VerifyWebhook(_ context.Context, _ []byte, _ string) (*provider.WebhookEvent, error) {
	return nil, nil
}
func (m *mockProvider) HealthCheck(_ context.Context) (*provider.HealthStatus, error) {
	return &provider.HealthStatus{
		Provider:  m.name,
		IsHealthy: m.healthy,
	}, nil
}

func setupRegistry(providers ...*mockProvider) *provider.Registry {
	reg := provider.NewRegistry()
	for _, p := range providers {
		_ = reg.Register(p)
	}
	return reg
}

func TestRouteByCountry(t *testing.T) {
	stripe := &mockProvider{name: "stripe", healthy: true}
	razorpay := &mockProvider{name: "razorpay", healthy: true}
	registry := setupRegistry(stripe, razorpay)
	engine := NewEngine(registry)

	// Rule: India routes to Razorpay
	rules := []domain.RoutingRule{
		{
			ID:       uuid.New(),
			Name:     "india_route",
			Priority: 1,
			IsActive: true,
			Conditions: []domain.RuleCondition{
				{Field: "country", Operator: "eq", Value: "IN"},
			},
			Action: domain.RuleAction{
				Type:       "direct",
				ProviderID: "razorpay",
			},
		},
		{
			ID:       uuid.New(),
			Name:     "default_route",
			Priority: 10,
			IsActive: true,
			Conditions: []domain.RuleCondition{},
			Action: domain.RuleAction{
				Type:       "direct",
				ProviderID: "stripe",
			},
		},
	}

	intent := &domain.PaymentIntent{
		ID:       uuid.New(),
		Amount:   decimal.NewFromInt(1000),
		Currency: "INR",
		Metadata: map[string]string{"country": "IN"},
	}

	decision, err := engine.Route(context.Background(), intent, rules)
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	if decision.ProviderID != "razorpay" {
		t.Errorf("expected provider razorpay, got %s", decision.ProviderID)
	}
}

func TestRouteByCurrency(t *testing.T) {
	stripe := &mockProvider{name: "stripe", healthy: true}
	razorpay := &mockProvider{name: "razorpay", healthy: true}
	registry := setupRegistry(stripe, razorpay)
	engine := NewEngine(registry)

	rules := []domain.RoutingRule{
		{
			ID:       uuid.New(),
			Name:     "inr_route",
			Priority: 1,
			IsActive: true,
			Conditions: []domain.RuleCondition{
				{Field: "currency", Operator: "eq", Value: "INR"},
			},
			Action: domain.RuleAction{
				Type:       "direct",
				ProviderID: "razorpay",
			},
		},
		{
			ID:       uuid.New(),
			Name:     "usd_route",
			Priority: 2,
			IsActive: true,
			Conditions: []domain.RuleCondition{
				{Field: "currency", Operator: "eq", Value: "USD"},
			},
			Action: domain.RuleAction{
				Type:       "direct",
				ProviderID: "stripe",
			},
		},
	}

	// Test INR routes to Razorpay
	intent := &domain.PaymentIntent{
		ID:       uuid.New(),
		Amount:   decimal.NewFromInt(5000),
		Currency: "INR",
		Metadata: map[string]string{},
	}

	decision, err := engine.Route(context.Background(), intent, rules)
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	if decision.ProviderID != "razorpay" {
		t.Errorf("expected provider razorpay for INR, got %s", decision.ProviderID)
	}

	// Test USD routes to Stripe
	intent.Currency = "USD"
	decision, err = engine.Route(context.Background(), intent, rules)
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	if decision.ProviderID != "stripe" {
		t.Errorf("expected provider stripe for USD, got %s", decision.ProviderID)
	}
}

func TestRouteByAmountThreshold(t *testing.T) {
	stripe := &mockProvider{name: "stripe", healthy: true}
	adyen := &mockProvider{name: "adyen", healthy: true}
	registry := setupRegistry(stripe, adyen)
	engine := NewEngine(registry)

	rules := []domain.RoutingRule{
		{
			ID:       uuid.New(),
			Name:     "high_value_route",
			Priority: 1,
			IsActive: true,
			Conditions: []domain.RuleCondition{
				{Field: "amount", Operator: "gt", Value: "100000"},
			},
			Action: domain.RuleAction{
				Type:       "direct",
				ProviderID: "adyen",
			},
		},
		{
			ID:       uuid.New(),
			Name:     "default_route",
			Priority: 10,
			IsActive: true,
			Conditions: []domain.RuleCondition{},
			Action: domain.RuleAction{
				Type:       "direct",
				ProviderID: "stripe",
			},
		},
	}

	// High value payment should go to Adyen
	intent := &domain.PaymentIntent{
		ID:       uuid.New(),
		Amount:   decimal.NewFromInt(500000),
		Currency: "USD",
		Metadata: map[string]string{},
	}

	decision, err := engine.Route(context.Background(), intent, rules)
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	if decision.ProviderID != "adyen" {
		t.Errorf("expected provider adyen for high-value, got %s", decision.ProviderID)
	}

	// Low value payment should go to Stripe (default)
	intent.Amount = decimal.NewFromInt(5000)
	decision, err = engine.Route(context.Background(), intent, rules)
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	if decision.ProviderID != "stripe" {
		t.Errorf("expected provider stripe for low-value, got %s", decision.ProviderID)
	}
}

func TestFallbackOnProviderFailure(t *testing.T) {
	stripe := &mockProvider{name: "stripe", healthy: true}
	razorpay := &mockProvider{name: "razorpay", healthy: true}
	adyen := &mockProvider{name: "adyen", healthy: true}
	registry := setupRegistry(stripe, razorpay, adyen)
	engine := NewEngine(registry)

	intent := &domain.PaymentIntent{
		ID:       uuid.New(),
		Amount:   decimal.NewFromInt(1000),
		Currency: "USD",
		Metadata: map[string]string{},
	}

	// Stripe already failed, should select a different provider
	failedProviders := []string{"stripe"}
	decision, err := engine.SelectFallback(context.Background(), intent, failedProviders)
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	if decision.ProviderID == "stripe" {
		t.Error("fallback should not select the failed provider")
	}
	if decision.ProviderID == "" {
		t.Error("fallback should select an available provider")
	}
}

func TestNoMatchingRuleReturnsError(t *testing.T) {
	stripe := &mockProvider{name: "stripe", healthy: true}
	registry := setupRegistry(stripe)
	engine := NewEngine(registry)

	// Rules that do not match the intent
	rules := []domain.RoutingRule{
		{
			ID:       uuid.New(),
			Name:     "japan_only",
			Priority: 1,
			IsActive: true,
			Conditions: []domain.RuleCondition{
				{Field: "country", Operator: "eq", Value: "JP"},
			},
			Action: domain.RuleAction{
				Type:       "direct",
				ProviderID: "stripe",
			},
		},
	}

	intent := &domain.PaymentIntent{
		ID:       uuid.New(),
		Amount:   decimal.NewFromInt(1000),
		Currency: "USD",
		Metadata: map[string]string{"country": "US"},
	}

	_, err := engine.Route(context.Background(), intent, rules)
	if err == nil {
		t.Error("expected error when no rules match, got nil")
	}
	if err != domain.ErrRoutingFailed {
		t.Errorf("expected ErrRoutingFailed, got %v", err)
	}
}

func TestPriorityOrdering(t *testing.T) {
	stripe := &mockProvider{name: "stripe", healthy: true}
	adyen := &mockProvider{name: "adyen", healthy: true}
	registry := setupRegistry(stripe, adyen)
	engine := NewEngine(registry)

	// Both rules match, but adyen has higher priority (lower number)
	rules := []domain.RoutingRule{
		{
			ID:       uuid.New(),
			Name:     "low_priority_stripe",
			Priority: 10,
			IsActive: true,
			Conditions: []domain.RuleCondition{
				{Field: "currency", Operator: "eq", Value: "USD"},
			},
			Action: domain.RuleAction{
				Type:       "direct",
				ProviderID: "stripe",
			},
		},
		{
			ID:       uuid.New(),
			Name:     "high_priority_adyen",
			Priority: 1,
			IsActive: true,
			Conditions: []domain.RuleCondition{
				{Field: "currency", Operator: "eq", Value: "USD"},
			},
			Action: domain.RuleAction{
				Type:       "direct",
				ProviderID: "adyen",
			},
		},
	}

	intent := &domain.PaymentIntent{
		ID:       uuid.New(),
		Amount:   decimal.NewFromInt(5000),
		Currency: "USD",
		Metadata: map[string]string{},
	}

	decision, err := engine.Route(context.Background(), intent, rules)
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	// Adyen should win because it has priority 1 (lower = higher priority)
	if decision.ProviderID != "adyen" {
		t.Errorf("expected provider adyen (priority 1), got %s", decision.ProviderID)
	}
}

func TestInactiveRulesSkipped(t *testing.T) {
	stripe := &mockProvider{name: "stripe", healthy: true}
	adyen := &mockProvider{name: "adyen", healthy: true}
	registry := setupRegistry(stripe, adyen)
	engine := NewEngine(registry)

	rules := []domain.RoutingRule{
		{
			ID:       uuid.New(),
			Name:     "disabled_adyen",
			Priority: 1,
			IsActive: false, // inactive
			Conditions: []domain.RuleCondition{
				{Field: "currency", Operator: "eq", Value: "USD"},
			},
			Action: domain.RuleAction{
				Type:       "direct",
				ProviderID: "adyen",
			},
		},
		{
			ID:       uuid.New(),
			Name:     "active_stripe",
			Priority: 5,
			IsActive: true,
			Conditions: []domain.RuleCondition{
				{Field: "currency", Operator: "eq", Value: "USD"},
			},
			Action: domain.RuleAction{
				Type:       "direct",
				ProviderID: "stripe",
			},
		},
	}

	intent := &domain.PaymentIntent{
		ID:       uuid.New(),
		Amount:   decimal.NewFromInt(1000),
		Currency: "USD",
		Metadata: map[string]string{},
	}

	decision, err := engine.Route(context.Background(), intent, rules)
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	if decision.ProviderID != "stripe" {
		t.Errorf("expected stripe (inactive adyen should be skipped), got %s", decision.ProviderID)
	}
}

func TestUnhealthyProviderSkipped(t *testing.T) {
	stripe := &mockProvider{name: "stripe", healthy: false} // unhealthy
	adyen := &mockProvider{name: "adyen", healthy: true}
	registry := setupRegistry(stripe, adyen)
	engine := NewEngine(registry)

	rules := []domain.RoutingRule{
		{
			ID:       uuid.New(),
			Name:     "stripe_first",
			Priority: 1,
			IsActive: true,
			Conditions: []domain.RuleCondition{},
			Action: domain.RuleAction{
				Type:       "direct",
				ProviderID: "stripe",
			},
		},
		{
			ID:       uuid.New(),
			Name:     "adyen_fallback",
			Priority: 2,
			IsActive: true,
			Conditions: []domain.RuleCondition{},
			Action: domain.RuleAction{
				Type:       "direct",
				ProviderID: "adyen",
			},
		},
	}

	intent := &domain.PaymentIntent{
		ID:       uuid.New(),
		Amount:   decimal.NewFromInt(1000),
		Currency: "USD",
		Metadata: map[string]string{},
	}

	decision, err := engine.Route(context.Background(), intent, rules)
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	if decision.ProviderID != "adyen" {
		t.Errorf("expected adyen (unhealthy stripe should be skipped), got %s", decision.ProviderID)
	}
}
