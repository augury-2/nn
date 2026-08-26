package handlers

import (
	"context"
	"encoding/json"
	"net/http"
	"time"

	"github.com/augury-2/nn/internal/domain"
	"github.com/augury-2/nn/internal/middleware"
	"github.com/google/uuid"
)

// RoutingStore defines the interface for routing rule persistence.
type RoutingStore interface {
	CreateRoutingRule(ctx context.Context, rule *domain.RoutingRule) error
	GetRoutingRules(ctx context.Context, merchantID uuid.UUID) ([]domain.RoutingRule, error)
	GetRoutingDecisions(ctx context.Context, merchantID uuid.UUID, limit int) ([]domain.RoutingDecision, error)
}

// RoutingHandler handles HTTP requests for routing rules and decisions.
type RoutingHandler struct {
	store RoutingStore
}

// NewRoutingHandler creates a new RoutingHandler.
func NewRoutingHandler(store RoutingStore) *RoutingHandler {
	return &RoutingHandler{
		store: store,
	}
}

// CreateRoutingRuleRequest represents the request body for creating a routing rule.
type CreateRoutingRuleRequest struct {
	Name       string               `json:"name"`
	Priority   int                  `json:"priority"`
	Type       string               `json:"type"`
	Conditions []domain.RuleCondition `json:"conditions"`
	Action     domain.RuleAction    `json:"action"`
	IsActive   bool                 `json:"is_active"`
}

// RoutingRuleResponse represents the API response for a routing rule.
type RoutingRuleResponse struct {
	ID         string               `json:"id"`
	MerchantID string               `json:"merchant_id"`
	Name       string               `json:"name"`
	Priority   int                  `json:"priority"`
	Type       string               `json:"type"`
	Conditions []domain.RuleCondition `json:"conditions"`
	Action     domain.RuleAction    `json:"action"`
	IsActive   bool                 `json:"is_active"`
	CreatedAt  string               `json:"created_at"`
	UpdatedAt  string               `json:"updated_at"`
}

// RoutingDecisionResponse represents the API response for a routing decision.
type RoutingDecisionResponse struct {
	ID              string `json:"id"`
	PaymentIntentID string `json:"payment_intent_id"`
	RuleID          string `json:"rule_id"`
	ProviderID      string `json:"provider_id"`
	Reason          string `json:"reason"`
	Latency         string `json:"latency"`
	CreatedAt       string `json:"created_at"`
}

// CreateRule handles POST /v1/routing-rules
func (h *RoutingHandler) CreateRule(w http.ResponseWriter, r *http.Request) {
	ctx := r.Context()

	mc, ok := middleware.GetMerchantContext(ctx)
	if !ok {
		writeJSON(w, http.StatusUnauthorized, ErrorResponse{
			Error:   "unauthorized",
			Message: "Merchant context not found",
		})
		return
	}

	var req CreateRoutingRuleRequest
	if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
		writeJSON(w, http.StatusBadRequest, ErrorResponse{
			Error:   "invalid_request",
			Message: "Invalid JSON request body",
		})
		return
	}

	// Validate required fields
	if req.Name == "" {
		writeJSON(w, http.StatusBadRequest, ErrorResponse{
			Error:   "validation_error",
			Message: "name is required",
		})
		return
	}

	now := time.Now().UTC()
	rule := &domain.RoutingRule{
		ID:         uuid.New(),
		MerchantID: mc.MerchantID,
		Name:       req.Name,
		Priority:   req.Priority,
		Type:       domain.RoutingRuleType(req.Type),
		Conditions: req.Conditions,
		Action:     req.Action,
		IsActive:   req.IsActive,
		CreatedAt:  now,
		UpdatedAt:  now,
	}

	if err := h.store.CreateRoutingRule(ctx, rule); err != nil {
		writeJSON(w, http.StatusInternalServerError, ErrorResponse{
			Error:   "internal_error",
			Message: "Failed to create routing rule",
		})
		return
	}

	writeJSON(w, http.StatusCreated, toRoutingRuleResponse(rule))
}

// GetDecisions handles GET /v1/routing-decisions
func (h *RoutingHandler) GetDecisions(w http.ResponseWriter, r *http.Request) {
	ctx := r.Context()

	mc, ok := middleware.GetMerchantContext(ctx)
	if !ok {
		writeJSON(w, http.StatusUnauthorized, ErrorResponse{
			Error:   "unauthorized",
			Message: "Merchant context not found",
		})
		return
	}

	decisions, err := h.store.GetRoutingDecisions(ctx, mc.MerchantID, 50)
	if err != nil {
		writeJSON(w, http.StatusInternalServerError, ErrorResponse{
			Error:   "internal_error",
			Message: "Failed to load routing decisions",
		})
		return
	}

	responses := make([]RoutingDecisionResponse, 0, len(decisions))
	for _, d := range decisions {
		responses = append(responses, RoutingDecisionResponse{
			ID:              d.ID.String(),
			PaymentIntentID: d.PaymentIntentID.String(),
			RuleID:          d.RuleID.String(),
			ProviderID:      d.ProviderID,
			Reason:          d.Reason,
			Latency:         d.Latency.String(),
			CreatedAt:       d.CreatedAt.Format(time.RFC3339),
		})
	}

	writeJSON(w, http.StatusOK, map[string]interface{}{
		"decisions": responses,
		"total":     len(responses),
	})
}

func toRoutingRuleResponse(rule *domain.RoutingRule) *RoutingRuleResponse {
	return &RoutingRuleResponse{
		ID:         rule.ID.String(),
		MerchantID: rule.MerchantID.String(),
		Name:       rule.Name,
		Priority:   rule.Priority,
		Type:       string(rule.Type),
		Conditions: rule.Conditions,
		Action:     rule.Action,
		IsActive:   rule.IsActive,
		CreatedAt:  rule.CreatedAt.Format(time.RFC3339),
		UpdatedAt:  rule.UpdatedAt.Format(time.RFC3339),
	}
}
