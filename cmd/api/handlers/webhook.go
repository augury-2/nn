package handlers

import (
	"io"
	"net/http"

	"github.com/augury-2/nn/internal/webhook"
	"github.com/go-chi/chi/v5"
)

// WebhookHandler handles incoming webhook events from payment providers.
type WebhookHandler struct {
	handler *webhook.Handler
}

// NewWebhookHandler creates a new WebhookHandler.
func NewWebhookHandler(handler *webhook.Handler) *WebhookHandler {
	return &WebhookHandler{
		handler: handler,
	}
}

// Receive handles POST /v1/webhooks/{provider}
// This endpoint receives webhook events from payment providers.
func (h *WebhookHandler) Receive(w http.ResponseWriter, r *http.Request) {
	ctx := r.Context()

	providerName := chi.URLParam(r, "provider")
	if providerName == "" {
		writeJSON(w, http.StatusBadRequest, ErrorResponse{
			Error:   "validation_error",
			Message: "provider name is required",
		})
		return
	}

	// Read the raw payload
	payload, err := io.ReadAll(r.Body)
	if err != nil {
		writeJSON(w, http.StatusBadRequest, ErrorResponse{
			Error:   "invalid_request",
			Message: "Failed to read request body",
		})
		return
	}

	// Get the signature from headers (different providers use different headers)
	signature := getWebhookSignature(r, providerName)

	// Process the webhook
	if err := h.handler.HandleWebhook(ctx, providerName, payload, signature); err != nil {
		writeJSON(w, http.StatusBadRequest, ErrorResponse{
			Error:   "webhook_error",
			Message: err.Error(),
		})
		return
	}

	// Always acknowledge receipt (providers expect 2xx)
	writeJSON(w, http.StatusOK, map[string]string{
		"status": "received",
	})
}

// getWebhookSignature extracts the webhook signature from the appropriate header.
func getWebhookSignature(r *http.Request, providerName string) string {
	switch providerName {
	case "stripe":
		return r.Header.Get("Stripe-Signature")
	case "razorpay":
		return r.Header.Get("X-Razorpay-Signature")
	default:
		// Fall back to a generic signature header
		return r.Header.Get("X-Webhook-Signature")
	}
}
