package webhook

import (
	"context"
	"errors"
	"testing"

	"github.com/augury-2/nn/internal/domain"
	"github.com/augury-2/nn/internal/provider"
	"github.com/google/uuid"
	"github.com/shopspring/decimal"
)

// mockEventStore implements EventStore for testing.
type mockEventStore struct {
	events map[string]*domain.WebhookEvent
	saved  []*domain.WebhookEvent
}

func newMockEventStore() *mockEventStore {
	return &mockEventStore{
		events: make(map[string]*domain.WebhookEvent),
		saved:  make([]*domain.WebhookEvent, 0),
	}
}

func (s *mockEventStore) SaveEvent(_ context.Context, event *domain.WebhookEvent) error {
	s.events[event.ProviderEventID] = event
	s.saved = append(s.saved, event)
	return nil
}

func (s *mockEventStore) GetEventByProviderID(_ context.Context, _ string, providerEventID string) (*domain.WebhookEvent, error) {
	if ev, ok := s.events[providerEventID]; ok {
		return ev, nil
	}
	return nil, errors.New("not found")
}

func (s *mockEventStore) UpdateEventStatus(_ context.Context, eventID uuid.UUID, status string, _ string) error {
	for _, ev := range s.events {
		if ev.ID == eventID {
			ev.Status = status
			return nil
		}
	}
	return nil
}

// mockWebhookProvider implements provider.Provider for webhook testing.
type mockWebhookProvider struct {
	name            string
	verifyErr       error
	webhookResponse *provider.WebhookEvent
}

func (m *mockWebhookProvider) Name() string { return m.name }
func (m *mockWebhookProvider) Authorize(_ context.Context, _ *provider.AuthorizeRequest) (*provider.AuthorizeResponse, error) {
	return nil, nil
}
func (m *mockWebhookProvider) Capture(_ context.Context, _ *provider.CaptureRequest) (*provider.CaptureResponse, error) {
	return nil, nil
}
func (m *mockWebhookProvider) Refund(_ context.Context, _ *provider.RefundRequest) (*provider.RefundResponse, error) {
	return nil, nil
}
func (m *mockWebhookProvider) GetTransaction(_ context.Context, _ string) (*provider.Transaction, error) {
	return nil, nil
}
func (m *mockWebhookProvider) VerifyWebhook(_ context.Context, _ []byte, _ string) (*provider.WebhookEvent, error) {
	if m.verifyErr != nil {
		return nil, m.verifyErr
	}
	return m.webhookResponse, nil
}
func (m *mockWebhookProvider) HealthCheck(_ context.Context) (*provider.HealthStatus, error) {
	return &provider.HealthStatus{Provider: m.name, IsHealthy: true}, nil
}

// mockPaymentStore implements PaymentStore for testing.
type mockPaymentStore struct {
	intents map[string]*domain.PaymentIntent
}

func newMockPaymentStore() *mockPaymentStore {
	return &mockPaymentStore{
		intents: make(map[string]*domain.PaymentIntent),
	}
}

func (s *mockPaymentStore) GetPaymentIntentByProviderTxn(_ context.Context, _ string, transactionID string) (*domain.PaymentIntent, error) {
	if intent, ok := s.intents[transactionID]; ok {
		return intent, nil
	}
	return nil, errors.New("not found")
}

func (s *mockPaymentStore) UpdatePaymentIntentStatus(_ context.Context, intentID uuid.UUID, status domain.PaymentStatus) error {
	for _, intent := range s.intents {
		if intent.ID == intentID {
			intent.Status = status
			return nil
		}
	}
	return nil
}

// mockDLQ implements DeadLetterQueue for testing.
type mockDLQ struct {
	events []*domain.WebhookEvent
}

func (d *mockDLQ) Enqueue(_ context.Context, event *domain.WebhookEvent, _ string) error {
	d.events = append(d.events, event)
	return nil
}

func setupWebhookHandler(verifyErr error, webhookEvent *provider.WebhookEvent) (*Handler, *mockEventStore, *mockPaymentStore) {
	providerMock := &mockWebhookProvider{
		name:            "stripe",
		verifyErr:       verifyErr,
		webhookResponse: webhookEvent,
	}

	registry := provider.NewRegistry()
	_ = registry.Register(providerMock)

	eventStore := newMockEventStore()
	paymentStore := newMockPaymentStore()
	dlq := &mockDLQ{}
	processor := NewProcessor(paymentStore, dlq, 3)
	handler := NewHandler(registry, eventStore, processor)

	return handler, eventStore, paymentStore
}

func TestDeduplication(t *testing.T) {
	webhookEvent := &provider.WebhookEvent{
		ID:            "evt_123",
		Type:          "payment_intent.succeeded",
		TransactionID: "txn_456",
		Status:        "succeeded",
		Amount:        decimal.NewFromInt(5000),
		Currency:      "USD",
	}

	handler, eventStore, paymentStore := setupWebhookHandler(nil, webhookEvent)

	// Add a payment intent so the processor can find it
	intentID := uuid.New()
	paymentStore.intents["txn_456"] = &domain.PaymentIntent{
		ID:     intentID,
		Status: domain.PaymentStatusProcessing,
	}

	ctx := context.Background()

	// First call should process successfully
	err := handler.HandleWebhook(ctx, "stripe", []byte(`{"type":"payment"}`), "sig_valid")
	if err != nil {
		t.Fatalf("first webhook call failed: %v", err)
	}

	if len(eventStore.saved) != 1 {
		t.Fatalf("expected 1 saved event, got %d", len(eventStore.saved))
	}

	// Second call with same event ID should be deduplicated (return nil, not save again)
	err = handler.HandleWebhook(ctx, "stripe", []byte(`{"type":"payment"}`), "sig_valid")
	if err != nil {
		t.Fatalf("second webhook call failed: %v", err)
	}

	// Should still be only 1 saved event (deduplicated)
	if len(eventStore.saved) != 1 {
		t.Errorf("expected 1 saved event after dedup, got %d", len(eventStore.saved))
	}
}

func TestSignatureVerification(t *testing.T) {
	webhookEvent := &provider.WebhookEvent{
		ID:            "evt_valid",
		Type:          "payment_intent.succeeded",
		TransactionID: "txn_789",
		Status:        "succeeded",
		Amount:        decimal.NewFromInt(1000),
		Currency:      "USD",
	}

	handler, _, paymentStore := setupWebhookHandler(nil, webhookEvent)

	paymentStore.intents["txn_789"] = &domain.PaymentIntent{
		ID:     uuid.New(),
		Status: domain.PaymentStatusProcessing,
	}

	ctx := context.Background()

	// Valid signature should succeed
	err := handler.HandleWebhook(ctx, "stripe", []byte(`{}`), "valid_sig")
	if err != nil {
		t.Errorf("expected successful verification, got error: %v", err)
	}
}

func TestInvalidSignatureRejected(t *testing.T) {
	// Provider returns verification error
	handler, eventStore, _ := setupWebhookHandler(
		domain.ErrWebhookVerificationFailed,
		nil,
	)

	ctx := context.Background()

	err := handler.HandleWebhook(ctx, "stripe", []byte(`{}`), "invalid_sig")
	if err == nil {
		t.Error("expected error for invalid signature, got nil")
	}

	// No events should be saved when signature verification fails
	if len(eventStore.saved) != 0 {
		t.Errorf("expected 0 saved events on failed verification, got %d", len(eventStore.saved))
	}
}

func TestEventPersistence(t *testing.T) {
	webhookEvent := &provider.WebhookEvent{
		ID:            "evt_persist",
		Type:          "payment_intent.authorized",
		TransactionID: "txn_persist",
		Status:        "authorized",
		Amount:        decimal.NewFromInt(2500),
		Currency:      "EUR",
	}

	handler, eventStore, paymentStore := setupWebhookHandler(nil, webhookEvent)

	paymentStore.intents["txn_persist"] = &domain.PaymentIntent{
		ID:     uuid.New(),
		Status: domain.PaymentStatusProcessing,
	}

	ctx := context.Background()
	err := handler.HandleWebhook(ctx, "stripe", []byte(`{"id":"evt_persist"}`), "sig")
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}

	// Verify the event was persisted
	if len(eventStore.saved) != 1 {
		t.Fatalf("expected 1 saved event, got %d", len(eventStore.saved))
	}

	saved := eventStore.saved[0]
	if saved.ProviderEventID != "evt_persist" {
		t.Errorf("expected provider event ID 'evt_persist', got %q", saved.ProviderEventID)
	}
	if saved.ProviderID != "stripe" {
		t.Errorf("expected provider ID 'stripe', got %q", saved.ProviderID)
	}
	if saved.EventType != "payment_intent.authorized" {
		t.Errorf("expected event type 'payment_intent.authorized', got %q", saved.EventType)
	}
	if saved.Status != "processed" {
		t.Errorf("expected status 'processed', got %q", saved.Status)
	}
}

func TestUnknownProviderRejected(t *testing.T) {
	webhookEvent := &provider.WebhookEvent{
		ID:   "evt_unknown",
		Type: "payment.captured",
	}

	handler, _, _ := setupWebhookHandler(nil, webhookEvent)

	ctx := context.Background()
	err := handler.HandleWebhook(ctx, "unknown_provider", []byte(`{}`), "sig")
	if err == nil {
		t.Error("expected error for unknown provider, got nil")
	}
}
