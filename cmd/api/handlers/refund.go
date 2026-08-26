package handlers

import (
	"context"
	"encoding/json"
	"net/http"
	"time"

	"github.com/augury-2/nn/internal/domain"
	"github.com/augury-2/nn/internal/middleware"
	"github.com/go-chi/chi/v5"
	"github.com/google/uuid"
	"github.com/shopspring/decimal"
)

// RefundStore defines the interface for refund persistence.
type RefundStore interface {
	CreateRefund(ctx context.Context, refund *domain.Refund) error
	GetRefund(ctx context.Context, id uuid.UUID) (*domain.Refund, error)
	GetPaymentIntent(ctx context.Context, id uuid.UUID) (*domain.PaymentIntent, error)
	UpdatePaymentIntent(ctx context.Context, intent *domain.PaymentIntent) error
}

// RefundHandler handles HTTP requests for refund operations.
type RefundHandler struct {
	store RefundStore
}

// NewRefundHandler creates a new RefundHandler.
func NewRefundHandler(store RefundStore) *RefundHandler {
	return &RefundHandler{
		store: store,
	}
}

// CreateRefundRequest represents the request body for creating a refund.
type CreateRefundRequest struct {
	PaymentIntentID string `json:"payment_intent_id"`
	Amount          string `json:"amount"`
	Reason          string `json:"reason"`
}

// RefundResponse represents the API response for a refund.
type RefundResponse struct {
	ID              string `json:"id"`
	PaymentIntentID string `json:"payment_intent_id"`
	MerchantID      string `json:"merchant_id"`
	Amount          string `json:"amount"`
	Currency        string `json:"currency"`
	Reason          string `json:"reason"`
	Status          string `json:"status"`
	CreatedAt       string `json:"created_at"`
	UpdatedAt       string `json:"updated_at"`
}

// Create handles POST /v1/refunds
func (h *RefundHandler) Create(w http.ResponseWriter, r *http.Request) {
	ctx := r.Context()

	mc, ok := middleware.GetMerchantContext(ctx)
	if !ok {
		writeJSON(w, http.StatusUnauthorized, ErrorResponse{
			Error:   "unauthorized",
			Message: "Merchant context not found",
		})
		return
	}

	var req CreateRefundRequest
	if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
		writeJSON(w, http.StatusBadRequest, ErrorResponse{
			Error:   "invalid_request",
			Message: "Invalid JSON request body",
		})
		return
	}

	// Validate required fields
	if req.PaymentIntentID == "" {
		writeJSON(w, http.StatusBadRequest, ErrorResponse{
			Error:   "validation_error",
			Message: "payment_intent_id is required",
		})
		return
	}

	if req.Amount == "" {
		writeJSON(w, http.StatusBadRequest, ErrorResponse{
			Error:   "validation_error",
			Message: "amount is required",
		})
		return
	}

	intentID, err := uuid.Parse(req.PaymentIntentID)
	if err != nil {
		writeJSON(w, http.StatusBadRequest, ErrorResponse{
			Error:   "validation_error",
			Message: "invalid payment_intent_id format",
		})
		return
	}

	refundAmount, err := decimal.NewFromString(req.Amount)
	if err != nil || refundAmount.LessThanOrEqual(decimal.Zero) {
		writeJSON(w, http.StatusBadRequest, ErrorResponse{
			Error:   "validation_error",
			Message: "amount must be a positive number",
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

	// Check refund does not exceed captured amount
	totalRefunded := intent.RefundedAmount.Add(refundAmount)
	if totalRefunded.GreaterThan(intent.CapturedAmount) {
		writeJSON(w, http.StatusBadRequest, ErrorResponse{
			Error:   "refund_exceeds_capture",
			Message: "Refund amount exceeds remaining captured amount",
		})
		return
	}

	// Determine target status
	targetStatus := domain.PaymentStatusPartiallyRefunded
	if totalRefunded.Equal(intent.CapturedAmount) {
		targetStatus = domain.PaymentStatusRefunded
	}

	// Apply state transition
	if err := domain.ApplyTransition(intent, targetStatus); err != nil {
		writeJSON(w, http.StatusConflict, ErrorResponse{
			Error:   "invalid_state",
			Message: err.Error(),
		})
		return
	}

	// Get idempotency key
	idempotencyKey := r.Header.Get(middleware.IdempotencyKeyHeader)

	// Create refund record
	now := time.Now().UTC()
	refund := &domain.Refund{
		ID:              uuid.New(),
		PaymentID:       intent.ID,
		PaymentIntentID: intent.ID,
		MerchantID:      mc.MerchantID,
		Amount:          refundAmount,
		Currency:        intent.Currency,
		Reason:          req.Reason,
		Status:          "pending",
		IdempotencyKey:  idempotencyKey,
		CreatedAt:       now,
		UpdatedAt:       now,
	}

	if err := h.store.CreateRefund(ctx, refund); err != nil {
		writeJSON(w, http.StatusInternalServerError, ErrorResponse{
			Error:   "internal_error",
			Message: "Failed to create refund",
		})
		return
	}

	// Update payment intent refunded amount
	intent.RefundedAmount = totalRefunded
	intent.UpdatedAt = now
	if err := h.store.UpdatePaymentIntent(ctx, intent); err != nil {
		// The refund record was already created, so we return an error indicating
		// that the refund exists but the intent update failed. This prevents
		// stale RefundedAmount which could allow over-refunding.
		writeJSON(w, http.StatusInternalServerError, ErrorResponse{
			Error:   "internal_error",
			Message: "Refund created but failed to update payment intent refunded amount",
		})
		return
	}

	writeJSON(w, http.StatusCreated, toRefundResponse(refund))
}

// Get handles GET /v1/refunds/{id}
func (h *RefundHandler) Get(w http.ResponseWriter, r *http.Request) {
	ctx := r.Context()

	idStr := chi.URLParam(r, "id")
	if idStr == "" {
		writeJSON(w, http.StatusBadRequest, ErrorResponse{
			Error:   "validation_error",
			Message: "id parameter is required",
		})
		return
	}

	id, err := uuid.Parse(idStr)
	if err != nil {
		writeJSON(w, http.StatusBadRequest, ErrorResponse{
			Error:   "validation_error",
			Message: "invalid id format",
		})
		return
	}

	refund, err := h.store.GetRefund(ctx, id)
	if err != nil {
		writeJSON(w, http.StatusNotFound, ErrorResponse{
			Error:   "not_found",
			Message: "Refund not found",
		})
		return
	}

	writeJSON(w, http.StatusOK, toRefundResponse(refund))
}

func toRefundResponse(refund *domain.Refund) *RefundResponse {
	return &RefundResponse{
		ID:              refund.ID.String(),
		PaymentIntentID: refund.PaymentIntentID.String(),
		MerchantID:      refund.MerchantID.String(),
		Amount:          refund.Amount.String(),
		Currency:        refund.Currency,
		Reason:          refund.Reason,
		Status:          refund.Status,
		CreatedAt:       refund.CreatedAt.Format(time.RFC3339),
		UpdatedAt:       refund.UpdatedAt.Format(time.RFC3339),
	}
}
