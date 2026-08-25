package handlers

import (
	"context"
	"encoding/json"
	"net/http"
	"time"

	"github.com/augury-2/nn/internal/domain"
	"github.com/augury-2/nn/internal/middleware"
	"github.com/augury-2/nn/internal/provider"
	"github.com/augury-2/nn/internal/routing"
	"github.com/go-chi/chi/v5"
	"github.com/google/uuid"
	"github.com/shopspring/decimal"
)

// PaymentStore defines the interface for payment persistence needed by payment handlers.
type PaymentStore interface {
	GetPaymentIntent(ctx context.Context, id uuid.UUID) (*domain.PaymentIntent, error)
	UpdatePaymentIntent(ctx context.Context, intent *domain.PaymentIntent) error
	CreatePaymentAttempt(ctx context.Context, attempt *domain.PaymentAttempt) error
	SaveRoutingDecision(ctx context.Context, decision *domain.RoutingDecision) error
	GetRoutingRules(ctx context.Context, merchantID uuid.UUID) ([]domain.RoutingRule, error)
}

// PaymentHandler handles HTTP requests for payment operations.
type PaymentHandler struct {
	store    PaymentStore
	router   routing.Router
	registry *provider.Registry
}

// NewPaymentHandler creates a new PaymentHandler.
func NewPaymentHandler(store PaymentStore, router routing.Router, registry *provider.Registry) *PaymentHandler {
	return &PaymentHandler{
		store:    store,
		router:   router,
		registry: registry,
	}
}

// ConfirmRequest represents the request body for confirming a payment.
type ConfirmRequest struct {
	PaymentMethodID string `json:"payment_method_id"`
	ReturnURL       string `json:"return_url"`
}

// CaptureRequest represents the request body for capturing a payment.
type CaptureRequest struct {
	Amount string `json:"amount,omitempty"`
}

// Confirm handles POST /v1/payments/{id}/confirm
// This triggers routing and authorization with the selected provider.
func (h *PaymentHandler) Confirm(w http.ResponseWriter, r *http.Request) {
	ctx := r.Context()

	mc, ok := middleware.GetMerchantContext(ctx)
	if !ok {
		writeJSON(w, http.StatusUnauthorized, ErrorResponse{
			Error:   "unauthorized",
			Message: "Merchant context not found",
		})
		return
	}

	idStr := chi.URLParam(r, "id")
	intentID, err := uuid.Parse(idStr)
	if err != nil {
		writeJSON(w, http.StatusBadRequest, ErrorResponse{
			Error:   "validation_error",
			Message: "invalid payment intent id",
		})
		return
	}

	var req ConfirmRequest
	if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
		writeJSON(w, http.StatusBadRequest, ErrorResponse{
			Error:   "invalid_request",
			Message: "Invalid JSON request body",
		})
		return
	}

	// Fetch the payment intent
	intent, err := h.store.GetPaymentIntent(ctx, intentID)
	if err != nil {
		writeJSON(w, http.StatusNotFound, ErrorResponse{
			Error:   "not_found",
			Message: "Payment intent not found",
		})
		return
	}

	// Verify merchant ownership
	if intent.MerchantID != mc.MerchantID {
		writeJSON(w, http.StatusNotFound, ErrorResponse{
			Error:   "not_found",
			Message: "Payment intent not found",
		})
		return
	}

	// Validate state transition to processing
	if err := domain.ApplyTransition(intent, domain.PaymentStatusProcessing); err != nil {
		writeJSON(w, http.StatusConflict, ErrorResponse{
			Error:   "invalid_state",
			Message: err.Error(),
		})
		return
	}

	// Get routing rules for this merchant
	rules, err := h.store.GetRoutingRules(ctx, mc.MerchantID)
	if err != nil {
		writeJSON(w, http.StatusInternalServerError, ErrorResponse{
			Error:   "internal_error",
			Message: "Failed to load routing rules",
		})
		return
	}

	// Route to a provider
	decision, err := h.router.Route(ctx, intent, rules)
	if err != nil {
		// Revert state on routing failure
		intent.Status = domain.PaymentStatusCreated
		writeJSON(w, http.StatusServiceUnavailable, ErrorResponse{
			Error:   "routing_failed",
			Message: "No suitable payment provider available",
		})
		return
	}

	// Save routing decision
	_ = h.store.SaveRoutingDecision(ctx, decision)

	// Get the selected provider
	p, err := h.registry.Get(decision.ProviderID)
	if err != nil {
		intent.Status = domain.PaymentStatusFailed
		_ = h.store.UpdatePaymentIntent(ctx, intent)
		writeJSON(w, http.StatusServiceUnavailable, ErrorResponse{
			Error:   "provider_error",
			Message: "Selected provider is unavailable",
		})
		return
	}

	// Create payment attempt
	attempt := &domain.PaymentAttempt{
		ID:              uuid.New(),
		PaymentIntentID: intent.ID,
		ProviderID:      decision.ProviderID,
		Status:          domain.AttemptStatusPending,
		Amount:          intent.Amount,
		Currency:        intent.Currency,
		CreatedAt:       time.Now().UTC(),
		UpdatedAt:       time.Now().UTC(),
	}

	_ = h.store.CreatePaymentAttempt(ctx, attempt)

	// Send authorization to provider
	start := time.Now()
	authResp, err := p.Authorize(ctx, &provider.AuthorizeRequest{
		IdempotencyKey:  intent.IdempotencyKey,
		Amount:          intent.Amount,
		Currency:        intent.Currency,
		PaymentMethodID: req.PaymentMethodID,
		Description:     intent.Description,
		ReturnURL:       req.ReturnURL,
	})

	attempt.Latency = time.Since(start)

	if err != nil {
		attempt.Status = domain.AttemptStatusFailed
		attempt.ErrorMessage = err.Error()
		_ = h.store.CreatePaymentAttempt(ctx, attempt)

		intent.Status = domain.PaymentStatusFailed
		_ = h.store.UpdatePaymentIntent(ctx, intent)

		writeJSON(w, http.StatusBadGateway, ErrorResponse{
			Error:   "provider_error",
			Message: "Payment authorization failed",
		})
		return
	}

	// Update attempt with provider response
	attempt.Status = domain.AttemptStatusSucceeded
	attempt.ProviderTransactionID = authResp.TransactionID
	_ = h.store.CreatePaymentAttempt(ctx, attempt)

	// Transition to authorized
	intent.Status = domain.PaymentStatusAuthorized
	intent.UpdatedAt = time.Now().UTC()
	_ = h.store.UpdatePaymentIntent(ctx, intent)

	writeJSON(w, http.StatusOK, toPaymentIntentResponse(intent))
}

// Capture handles POST /v1/payments/{id}/capture
func (h *PaymentHandler) Capture(w http.ResponseWriter, r *http.Request) {
	ctx := r.Context()

	mc, ok := middleware.GetMerchantContext(ctx)
	if !ok {
		writeJSON(w, http.StatusUnauthorized, ErrorResponse{
			Error:   "unauthorized",
			Message: "Merchant context not found",
		})
		return
	}

	idStr := chi.URLParam(r, "id")
	intentID, err := uuid.Parse(idStr)
	if err != nil {
		writeJSON(w, http.StatusBadRequest, ErrorResponse{
			Error:   "validation_error",
			Message: "invalid payment id",
		})
		return
	}

	var req CaptureRequest
	// Body is optional for full capture
	_ = json.NewDecoder(r.Body).Decode(&req)

	// Fetch the payment intent
	intent, err := h.store.GetPaymentIntent(ctx, intentID)
	if err != nil {
		writeJSON(w, http.StatusNotFound, ErrorResponse{
			Error:   "not_found",
			Message: "Payment intent not found",
		})
		return
	}

	// Verify merchant ownership
	if intent.MerchantID != mc.MerchantID {
		writeJSON(w, http.StatusNotFound, ErrorResponse{
			Error:   "not_found",
			Message: "Payment intent not found",
		})
		return
	}

	// Determine capture amount
	captureAmount := intent.Amount
	if req.Amount != "" {
		captureAmount, err = decimal.NewFromString(req.Amount)
		if err != nil || captureAmount.LessThanOrEqual(decimal.Zero) {
			writeJSON(w, http.StatusBadRequest, ErrorResponse{
				Error:   "validation_error",
				Message: "amount must be a positive number",
			})
			return
		}
	}

	if captureAmount.GreaterThan(intent.Amount) {
		writeJSON(w, http.StatusBadRequest, ErrorResponse{
			Error:   "validation_error",
			Message: "capture amount exceeds authorized amount",
		})
		return
	}

	// Validate state transition
	if err := domain.ApplyTransition(intent, domain.PaymentStatusCaptured); err != nil {
		writeJSON(w, http.StatusConflict, ErrorResponse{
			Error:   "invalid_state",
			Message: err.Error(),
		})
		return
	}

	// Update captured amount
	intent.CapturedAmount = captureAmount
	intent.UpdatedAt = time.Now().UTC()
	_ = h.store.UpdatePaymentIntent(ctx, intent)

	writeJSON(w, http.StatusOK, toPaymentIntentResponse(intent))
}
