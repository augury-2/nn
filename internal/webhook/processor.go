package webhook

import (
	"context"
	"fmt"
	"log"
	"time"

	"github.com/augury-2/nn/internal/domain"
	"github.com/augury-2/nn/internal/provider"
	"github.com/google/uuid"
)

// PaymentStore defines the interface for updating payment state from webhook events.
type PaymentStore interface {
	// GetPaymentIntentByProviderTxn retrieves a payment intent by provider transaction ID.
	GetPaymentIntentByProviderTxn(ctx context.Context, providerID, transactionID string) (*domain.PaymentIntent, error)

	// UpdatePaymentIntentStatus updates the status of a payment intent.
	UpdatePaymentIntentStatus(ctx context.Context, intentID uuid.UUID, status domain.PaymentStatus) error
}

// DeadLetterQueue defines the interface for handling failed webhook events.
type DeadLetterQueue interface {
	// Enqueue adds a failed event to the dead letter queue for later retry.
	Enqueue(ctx context.Context, event *domain.WebhookEvent, reason string) error
}

// Processor handles the business logic of processing webhook events.
type Processor struct {
	paymentStore PaymentStore
	dlq          DeadLetterQueue
	maxRetries   int
}

// NewProcessor creates a new webhook event processor.
func NewProcessor(paymentStore PaymentStore, dlq DeadLetterQueue, maxRetries int) *Processor {
	if maxRetries <= 0 {
		maxRetries = 3
	}
	return &Processor{
		paymentStore: paymentStore,
		dlq:          dlq,
		maxRetries:   maxRetries,
	}
}

// Process handles a single webhook event, updating payment state accordingly.
// Processing is idempotent - reprocessing the same event produces the same result.
func (p *Processor) Process(ctx context.Context, event *domain.WebhookEvent, webhookData *provider.WebhookEvent) error {
	if event.Attempts >= p.maxRetries {
		return p.sendToDeadLetter(ctx, event, "max retries exceeded")
	}

	event.Attempts++

	// Map the webhook event type to a payment state transition
	newStatus, err := mapEventToStatus(webhookData.Type, webhookData.Status)
	if err != nil {
		log.Printf("webhook processor: unhandled event type %q status %q: %v",
			webhookData.Type, webhookData.Status, err)
		return nil // Acknowledge but do not process unknown event types
	}

	// Look up the associated payment intent
	transactionID := webhookData.TransactionID
	intent, err := p.paymentStore.GetPaymentIntentByProviderTxn(ctx, event.ProviderID, transactionID)
	if err != nil {
		return fmt.Errorf("failed to find payment intent for transaction %s: %w", transactionID, err)
	}

	// Apply the state transition (idempotent - if already in target state, no-op)
	if intent.Status == newStatus {
		// Already in the desired state - idempotent success
		return nil
	}

	// Validate the transition is legal
	if !domain.CanTransition(intent.Status, newStatus) {
		log.Printf("webhook processor: illegal transition from %s to %s for intent %s (event %s)",
			intent.Status, newStatus, intent.ID, event.ID)
		return nil // Do not retry illegal transitions
	}

	// Apply the transition
	if err := p.paymentStore.UpdatePaymentIntentStatus(ctx, intent.ID, newStatus); err != nil {
		return fmt.Errorf("failed to update payment intent status: %w", err)
	}

	now := time.Now().UTC()
	event.ProcessedAt = &now
	event.Status = "processed"

	return nil
}

// sendToDeadLetter moves a failed event to the dead letter queue.
func (p *Processor) sendToDeadLetter(ctx context.Context, event *domain.WebhookEvent, reason string) error {
	if p.dlq == nil {
		log.Printf("webhook processor: no DLQ configured, dropping event %s: %s", event.ID, reason)
		return fmt.Errorf("event %s exceeded max retries: %s", event.ID, reason)
	}
	return p.dlq.Enqueue(ctx, event, reason)
}

// mapEventToStatus maps provider webhook event types to domain payment statuses.
func mapEventToStatus(eventType, eventStatus string) (domain.PaymentStatus, error) {
	// Normalize common provider event types
	switch eventType {
	case "payment_intent.succeeded", "payment.captured", "order.paid":
		return domain.PaymentStatusCaptured, nil

	case "payment_intent.payment_failed", "payment.failed", "order.failed":
		return domain.PaymentStatusFailed, nil

	case "payment_intent.authorized", "payment.authorized":
		return domain.PaymentStatusAuthorized, nil

	case "charge.refunded", "refund.processed", "payment.refunded":
		return domain.PaymentStatusRefunded, nil

	case "charge.dispute.created", "payment.dispute.created":
		return domain.PaymentStatusDisputed, nil

	case "payment_intent.canceled", "payment.cancelled":
		return domain.PaymentStatusCancelled, nil
	}

	// Try mapping by status field
	switch eventStatus {
	case "succeeded", "captured":
		return domain.PaymentStatusCaptured, nil
	case "failed":
		return domain.PaymentStatusFailed, nil
	case "authorized":
		return domain.PaymentStatusAuthorized, nil
	case "refunded":
		return domain.PaymentStatusRefunded, nil
	default:
		return "", fmt.Errorf("unmapped event type %q with status %q", eventType, eventStatus)
	}
}
