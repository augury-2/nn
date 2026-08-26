// Package handlers implements HTTP handlers for the PAYOS API.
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

// PaymentIntentStore defines the interface for payment intent persistence.
type PaymentIntentStore interface {
	CreatePaymentIntent(ctx context.Context, intent *domain.PaymentIntent) error
	GetPaymentIntent(ctx context.Context, id uuid.UUID) (*domain.PaymentIntent, error)
	GetPaymentIntentByIdempotencyKey(ctx context.Context, merchantID uuid.UUID, key string) (*domain.PaymentIntent, error)
}

// PaymentIntentHandler handles HTTP requests for payment intents.
type PaymentIntentHandler struct {
	store PaymentIntentStore
}

// NewPaymentIntentHandler creates a new PaymentIntentHandler.
func NewPaymentIntentHandler(store PaymentIntentStore) *PaymentIntentHandler {
	return &PaymentIntentHandler{
		store: store,
	}
}

// CreatePaymentIntentRequest represents the request body for creating a payment intent.
type CreatePaymentIntentRequest struct {
	Amount          string            `json:"amount"`
	Currency        string            `json:"currency"`
	Description     string            `json:"description"`
	CustomerID      *string           `json:"customer_id,omitempty"`
	PaymentMethodID *string           `json:"payment_method_id,omitempty"`
	Metadata        map[string]string `json:"metadata"`
}

// PaymentIntentResponse represents the API response for a payment intent.
type PaymentIntentResponse struct {
	ID              string            `json:"id"`
	MerchantID      string            `json:"merchant_id"`
	CustomerID      *string           `json:"customer_id,omitempty"`
	Amount          string            `json:"amount"`
	Currency        string            `json:"currency"`
	Description     string            `json:"description"`
	Status          string            `json:"status"`
	CapturedAmount  string            `json:"captured_amount"`
	RefundedAmount  string            `json:"refunded_amount"`
	Metadata        map[string]string `json:"metadata"`
	CreatedAt       string            `json:"created_at"`
	UpdatedAt       string            `json:"updated_at"`
}

// Create handles POST /v1/payment-intents
func (h *PaymentIntentHandler) Create(w http.ResponseWriter, r *http.Request) {
	ctx := r.Context()

	// Get merchant context from auth middleware
	mc, ok := middleware.GetMerchantContext(ctx)
	if !ok {
		writeJSON(w, http.StatusUnauthorized, ErrorResponse{
			Error:   "unauthorized",
			Message: "Merchant context not found",
		})
		return
	}

	// Parse request body
	var req CreatePaymentIntentRequest
	if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
		writeJSON(w, http.StatusBadRequest, ErrorResponse{
			Error:   "invalid_request",
			Message: "Invalid JSON request body",
		})
		return
	}

	// Validate required fields
	if req.Amount == "" {
		writeJSON(w, http.StatusBadRequest, ErrorResponse{
			Error:   "validation_error",
			Message: "amount is required",
		})
		return
	}
	if req.Currency == "" {
		writeJSON(w, http.StatusBadRequest, ErrorResponse{
			Error:   "validation_error",
			Message: "currency is required",
		})
		return
	}

	// Parse amount
	amount, err := decimal.NewFromString(req.Amount)
	if err != nil || amount.LessThanOrEqual(decimal.Zero) {
		writeJSON(w, http.StatusBadRequest, ErrorResponse{
			Error:   "validation_error",
			Message: "amount must be a positive number",
		})
		return
	}

	// Get idempotency key
	idempotencyKey := r.Header.Get(middleware.IdempotencyKeyHeader)

	// Check for existing intent with same idempotency key
	if idempotencyKey != "" {
		existing, err := h.store.GetPaymentIntentByIdempotencyKey(ctx, mc.MerchantID, idempotencyKey)
		if err == nil && existing != nil {
			writeJSON(w, http.StatusOK, toPaymentIntentResponse(existing))
			return
		}
	}

	// Parse optional fields
	var customerID *uuid.UUID
	if req.CustomerID != nil {
		id, err := uuid.Parse(*req.CustomerID)
		if err != nil {
			writeJSON(w, http.StatusBadRequest, ErrorResponse{
				Error:   "validation_error",
				Message: "invalid customer_id format",
			})
			return
		}
		customerID = &id
	}

	var paymentMethodID *uuid.UUID
	if req.PaymentMethodID != nil {
		id, err := uuid.Parse(*req.PaymentMethodID)
		if err != nil {
			writeJSON(w, http.StatusBadRequest, ErrorResponse{
				Error:   "validation_error",
				Message: "invalid payment_method_id format",
			})
			return
		}
		paymentMethodID = &id
	}

	now := time.Now().UTC()
	intent := &domain.PaymentIntent{
		ID:              uuid.New(),
		MerchantID:      mc.MerchantID,
		CustomerID:      customerID,
		IdempotencyKey:  idempotencyKey,
		Amount:          amount,
		Currency:        req.Currency,
		Description:     req.Description,
		Status:          domain.PaymentStatusCreated,
		PaymentMethodID: paymentMethodID,
		Metadata:        req.Metadata,
		CapturedAmount:  decimal.Zero,
		RefundedAmount:  decimal.Zero,
		CreatedAt:       now,
		UpdatedAt:       now,
	}

	if err := h.store.CreatePaymentIntent(ctx, intent); err != nil {
		writeJSON(w, http.StatusInternalServerError, ErrorResponse{
			Error:   "internal_error",
			Message: "Failed to create payment intent",
		})
		return
	}

	writeJSON(w, http.StatusCreated, toPaymentIntentResponse(intent))
}

// Get handles GET /v1/payment-intents/{id}
func (h *PaymentIntentHandler) Get(w http.ResponseWriter, r *http.Request) {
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

	intent, err := h.store.GetPaymentIntent(ctx, id)
	if err != nil {
		writeJSON(w, http.StatusNotFound, ErrorResponse{
			Error:   "not_found",
			Message: "Payment intent not found",
		})
		return
	}

	writeJSON(w, http.StatusOK, toPaymentIntentResponse(intent))
}

func toPaymentIntentResponse(intent *domain.PaymentIntent) *PaymentIntentResponse {
	resp := &PaymentIntentResponse{
		ID:             intent.ID.String(),
		MerchantID:     intent.MerchantID.String(),
		Amount:         intent.Amount.String(),
		Currency:       intent.Currency,
		Description:    intent.Description,
		Status:         string(intent.Status),
		CapturedAmount: intent.CapturedAmount.String(),
		RefundedAmount: intent.RefundedAmount.String(),
		Metadata:       intent.Metadata,
		CreatedAt:      intent.CreatedAt.Format(time.RFC3339),
		UpdatedAt:      intent.UpdatedAt.Format(time.RFC3339),
	}
	if intent.CustomerID != nil {
		s := intent.CustomerID.String()
		resp.CustomerID = &s
	}
	return resp
}
