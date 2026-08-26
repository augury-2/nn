// Package webhook handles processing of payment provider webhook events.
package webhook

import (
	"context"
	"fmt"
	"sync"
	"time"

	"github.com/augury-2/nn/internal/domain"
	"github.com/augury-2/nn/internal/provider"
	"github.com/google/uuid"
)

// EventStore defines the interface for persisting webhook events.
type EventStore interface {
	// SaveEvent persists a webhook event.
	SaveEvent(ctx context.Context, event *domain.WebhookEvent) error

	// GetEventByProviderID retrieves an event by its provider-assigned ID for deduplication.
	GetEventByProviderID(ctx context.Context, providerID, providerEventID string) (*domain.WebhookEvent, error)

	// UpdateEventStatus updates the processing status of an event.
	UpdateEventStatus(ctx context.Context, eventID uuid.UUID, status string, errMsg string) error
}

// Handler handles incoming webhook events from payment providers.
type Handler struct {
	registry   *provider.Registry
	store      EventStore
	processor  *Processor
	mu         sync.Mutex
}

// NewHandler creates a new webhook handler.
func NewHandler(registry *provider.Registry, store EventStore, processor *Processor) *Handler {
	return &Handler{
		registry:  registry,
		store:     store,
		processor: processor,
	}
}

// HandleWebhook processes an incoming webhook from a specific provider.
// It verifies the signature, deduplicates, persists, and dispatches for processing.
func (h *Handler) HandleWebhook(ctx context.Context, providerName string, payload []byte, signature string) error {
	// Get the provider adapter
	p, err := h.registry.Get(providerName)
	if err != nil {
		return fmt.Errorf("unknown provider %q: %w", providerName, domain.ErrProviderNotFound)
	}

	// Verify webhook signature
	webhookEvent, err := p.VerifyWebhook(ctx, payload, signature)
	if err != nil {
		return fmt.Errorf("webhook verification failed: %w", err)
	}

	// Deduplicate by provider event ID
	existing, err := h.store.GetEventByProviderID(ctx, providerName, webhookEvent.ID)
	if err == nil && existing != nil {
		// Event already processed - return success (idempotent)
		return nil
	}

	// Create domain event
	event := &domain.WebhookEvent{
		ID:              uuid.New(),
		ProviderID:      providerName,
		EventType:       webhookEvent.Type,
		ProviderEventID: webhookEvent.ID,
		Payload:         payload,
		Status:          "received",
		Attempts:        0,
		Metadata: map[string]string{
			"transaction_id": webhookEvent.TransactionID,
		},
		CreatedAt: time.Now().UTC(),
	}

	// Persist the event
	if err := h.store.SaveEvent(ctx, event); err != nil {
		return fmt.Errorf("failed to persist webhook event: %w", err)
	}

	// Dispatch for async processing
	if err := h.processor.Process(ctx, event, webhookEvent); err != nil {
		// Mark as failed but do not return error to provider (acknowledge receipt)
		_ = h.store.UpdateEventStatus(ctx, event.ID, "failed", err.Error())
		return nil
	}

	// Mark as processed
	_ = h.store.UpdateEventStatus(ctx, event.ID, "processed", "")

	return nil
}
