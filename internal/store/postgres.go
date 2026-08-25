// Package store provides persistence implementations for the PAYOS platform.
package store

import (
	"context"
	"encoding/json"
	"fmt"
	"sync"

	"github.com/augury-2/nn/internal/domain"
	"github.com/google/uuid"
	"github.com/jackc/pgx/v5/pgxpool"
)

// PostgresConfig holds configuration for the PostgreSQL connection.
type PostgresConfig struct {
	Host     string
	Port     int
	Database string
	User     string
	Password string
	SSLMode  string
}

// DSN returns the PostgreSQL connection string.
func (c PostgresConfig) DSN() string {
	sslMode := c.SSLMode
	if sslMode == "" {
		sslMode = "disable"
	}
	return fmt.Sprintf("postgres://%s:%s@%s:%d/%s?sslmode=%s",
		c.User, c.Password, c.Host, c.Port, c.Database, sslMode)
}

// PostgresStore implements payment persistence using PostgreSQL.
type PostgresStore struct {
	pool *pgxpool.Pool
}

// NewPostgresStore creates a new PostgreSQL store.
func NewPostgresStore(pool *pgxpool.Pool) *PostgresStore {
	return &PostgresStore{
		pool: pool,
	}
}

// CreatePaymentIntent persists a new payment intent.
func (s *PostgresStore) CreatePaymentIntent(ctx context.Context, intent *domain.PaymentIntent) error {
	query := `
		INSERT INTO payment_intents (id, merchant_id, customer_id, idempotency_key, amount, currency, description, status, payment_method_id, metadata, captured_amount, refunded_amount, created_at, updated_at)
		VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13, $14)
	`
	_, err := s.pool.Exec(ctx, query,
		intent.ID, intent.MerchantID, intent.CustomerID, intent.IdempotencyKey,
		intent.Amount, intent.Currency, intent.Description, intent.Status,
		intent.PaymentMethodID, intent.Metadata, intent.CapturedAmount,
		intent.RefundedAmount, intent.CreatedAt, intent.UpdatedAt,
	)
	return err
}

// GetPaymentIntent retrieves a payment intent by ID.
func (s *PostgresStore) GetPaymentIntent(ctx context.Context, id uuid.UUID) (*domain.PaymentIntent, error) {
	query := `
		SELECT id, merchant_id, customer_id, idempotency_key, amount, currency, description, status, payment_method_id, captured_amount, refunded_amount, created_at, updated_at
		FROM payment_intents
		WHERE id = $1
	`
	row := s.pool.QueryRow(ctx, query, id)

	var intent domain.PaymentIntent
	err := row.Scan(
		&intent.ID, &intent.MerchantID, &intent.CustomerID, &intent.IdempotencyKey,
		&intent.Amount, &intent.Currency, &intent.Description, &intent.Status,
		&intent.PaymentMethodID, &intent.CapturedAmount, &intent.RefundedAmount,
		&intent.CreatedAt, &intent.UpdatedAt,
	)
	if err != nil {
		return nil, fmt.Errorf("%w: %v", domain.ErrPaymentNotFound, err)
	}

	return &intent, nil
}

// GetPaymentIntentByIdempotencyKey retrieves a payment intent by merchant ID and idempotency key.
func (s *PostgresStore) GetPaymentIntentByIdempotencyKey(ctx context.Context, merchantID uuid.UUID, key string) (*domain.PaymentIntent, error) {
	query := `
		SELECT id, merchant_id, customer_id, idempotency_key, amount, currency, description, status, payment_method_id, captured_amount, refunded_amount, created_at, updated_at
		FROM payment_intents
		WHERE merchant_id = $1 AND idempotency_key = $2
	`
	row := s.pool.QueryRow(ctx, query, merchantID, key)

	var intent domain.PaymentIntent
	err := row.Scan(
		&intent.ID, &intent.MerchantID, &intent.CustomerID, &intent.IdempotencyKey,
		&intent.Amount, &intent.Currency, &intent.Description, &intent.Status,
		&intent.PaymentMethodID, &intent.CapturedAmount, &intent.RefundedAmount,
		&intent.CreatedAt, &intent.UpdatedAt,
	)
	if err != nil {
		return nil, fmt.Errorf("%w: %v", domain.ErrPaymentNotFound, err)
	}

	return &intent, nil
}

// UpdatePaymentIntent updates an existing payment intent.
func (s *PostgresStore) UpdatePaymentIntent(ctx context.Context, intent *domain.PaymentIntent) error {
	query := `
		UPDATE payment_intents
		SET status = $2, captured_amount = $3, refunded_amount = $4, updated_at = $5
		WHERE id = $1
	`
	_, err := s.pool.Exec(ctx, query,
		intent.ID, intent.Status, intent.CapturedAmount, intent.RefundedAmount, intent.UpdatedAt,
	)
	return err
}

// GetPaymentIntentByProviderTxn retrieves a payment intent by provider transaction ID.
func (s *PostgresStore) GetPaymentIntentByProviderTxn(ctx context.Context, providerID, transactionID string) (*domain.PaymentIntent, error) {
	query := `
		SELECT pi.id, pi.merchant_id, pi.customer_id, pi.idempotency_key, pi.amount, pi.currency, pi.description, pi.status, pi.payment_method_id, pi.captured_amount, pi.refunded_amount, pi.created_at, pi.updated_at
		FROM payment_intents pi
		JOIN payment_attempts pa ON pa.payment_intent_id = pi.id
		WHERE pa.provider_id = $1 AND pa.provider_transaction_id = $2
		LIMIT 1
	`
	row := s.pool.QueryRow(ctx, query, providerID, transactionID)

	var intent domain.PaymentIntent
	err := row.Scan(
		&intent.ID, &intent.MerchantID, &intent.CustomerID, &intent.IdempotencyKey,
		&intent.Amount, &intent.Currency, &intent.Description, &intent.Status,
		&intent.PaymentMethodID, &intent.CapturedAmount, &intent.RefundedAmount,
		&intent.CreatedAt, &intent.UpdatedAt,
	)
	if err != nil {
		return nil, fmt.Errorf("%w: %v", domain.ErrPaymentNotFound, err)
	}

	return &intent, nil
}

// UpdatePaymentIntentStatus updates only the status of a payment intent.
func (s *PostgresStore) UpdatePaymentIntentStatus(ctx context.Context, intentID uuid.UUID, status domain.PaymentStatus) error {
	query := `UPDATE payment_intents SET status = $2, updated_at = now() WHERE id = $1`
	_, err := s.pool.Exec(ctx, query, intentID, status)
	return err
}

// CreatePaymentAttempt persists a payment attempt.
func (s *PostgresStore) CreatePaymentAttempt(ctx context.Context, attempt *domain.PaymentAttempt) error {
	query := `
		INSERT INTO payment_attempts (id, payment_intent_id, provider_id, provider_transaction_id, status, amount, currency, error_code, error_message, latency, created_at, updated_at)
		VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12)
	`
	_, err := s.pool.Exec(ctx, query,
		attempt.ID, attempt.PaymentIntentID, attempt.ProviderID, attempt.ProviderTransactionID,
		attempt.Status, attempt.Amount, attempt.Currency, attempt.ErrorCode, attempt.ErrorMessage,
		attempt.Latency, attempt.CreatedAt, attempt.UpdatedAt,
	)
	return err
}

// CreateRefund persists a refund.
func (s *PostgresStore) CreateRefund(ctx context.Context, refund *domain.Refund) error {
	query := `
		INSERT INTO refunds (id, payment_id, payment_intent_id, merchant_id, amount, currency, reason, status, provider_refund_id, idempotency_key, created_at, updated_at)
		VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12)
	`
	_, err := s.pool.Exec(ctx, query,
		refund.ID, refund.PaymentID, refund.PaymentIntentID, refund.MerchantID,
		refund.Amount, refund.Currency, refund.Reason, refund.Status,
		refund.ProviderRefundID, refund.IdempotencyKey, refund.CreatedAt, refund.UpdatedAt,
	)
	return err
}

// GetRefund retrieves a refund by ID.
func (s *PostgresStore) GetRefund(ctx context.Context, id uuid.UUID) (*domain.Refund, error) {
	query := `
		SELECT id, payment_id, payment_intent_id, merchant_id, amount, currency, reason, status, provider_refund_id, idempotency_key, created_at, updated_at
		FROM refunds
		WHERE id = $1
	`
	row := s.pool.QueryRow(ctx, query, id)

	var refund domain.Refund
	err := row.Scan(
		&refund.ID, &refund.PaymentID, &refund.PaymentIntentID, &refund.MerchantID,
		&refund.Amount, &refund.Currency, &refund.Reason, &refund.Status,
		&refund.ProviderRefundID, &refund.IdempotencyKey, &refund.CreatedAt, &refund.UpdatedAt,
	)
	if err != nil {
		return nil, fmt.Errorf("refund not found: %v", err)
	}

	return &refund, nil
}

// SaveRoutingDecision persists a routing decision.
func (s *PostgresStore) SaveRoutingDecision(ctx context.Context, decision *domain.RoutingDecision) error {
	query := `
		INSERT INTO routing_decisions (id, payment_intent_id, rule_id, provider_id, reason, latency, created_at)
		VALUES ($1, $2, $3, $4, $5, $6, $7)
	`
	_, err := s.pool.Exec(ctx, query,
		decision.ID, decision.PaymentIntentID, decision.RuleID,
		decision.ProviderID, decision.Reason, decision.Latency, decision.CreatedAt,
	)
	return err
}

// GetRoutingRules retrieves active routing rules for a merchant.
func (s *PostgresStore) GetRoutingRules(ctx context.Context, merchantID uuid.UUID) ([]domain.RoutingRule, error) {
	query := `
		SELECT id, merchant_id, name, priority, type, conditions, is_active, created_at, updated_at
		FROM routing_rules
		WHERE merchant_id = $1 AND is_active = true
		ORDER BY priority ASC
	`
	rows, err := s.pool.Query(ctx, query, merchantID)
	if err != nil {
		return nil, err
	}
	defer rows.Close()

	var rules []domain.RoutingRule
	for rows.Next() {
		var rule domain.RoutingRule
		var conditionsJSON []byte
		err := rows.Scan(
			&rule.ID, &rule.MerchantID, &rule.Name, &rule.Priority,
			&rule.Type, &conditionsJSON, &rule.IsActive, &rule.CreatedAt, &rule.UpdatedAt,
		)
		if err != nil {
			return nil, err
		}
		// Unmarshal the JSONB conditions column into the Conditions field
		if len(conditionsJSON) > 0 {
			if err := json.Unmarshal(conditionsJSON, &rule.Conditions); err != nil {
				return nil, fmt.Errorf("failed to unmarshal conditions for rule %s: %w", rule.ID, err)
			}
		}
		rules = append(rules, rule)
	}

	return rules, rows.Err()
}

// CreateRoutingRule persists a new routing rule.
func (s *PostgresStore) CreateRoutingRule(ctx context.Context, rule *domain.RoutingRule) error {
	query := `
		INSERT INTO routing_rules (id, merchant_id, name, priority, type, is_active, created_at, updated_at)
		VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
	`
	_, err := s.pool.Exec(ctx, query,
		rule.ID, rule.MerchantID, rule.Name, rule.Priority,
		rule.Type, rule.IsActive, rule.CreatedAt, rule.UpdatedAt,
	)
	return err
}

// GetRoutingDecisions retrieves recent routing decisions for a merchant.
func (s *PostgresStore) GetRoutingDecisions(ctx context.Context, merchantID uuid.UUID, limit int) ([]domain.RoutingDecision, error) {
	query := `
		SELECT rd.id, rd.payment_intent_id, rd.rule_id, rd.provider_id, rd.reason, rd.latency, rd.created_at
		FROM routing_decisions rd
		JOIN payment_intents pi ON pi.id = rd.payment_intent_id
		WHERE pi.merchant_id = $1
		ORDER BY rd.created_at DESC
		LIMIT $2
	`
	rows, err := s.pool.Query(ctx, query, merchantID, limit)
	if err != nil {
		return nil, err
	}
	defer rows.Close()

	var decisions []domain.RoutingDecision
	for rows.Next() {
		var d domain.RoutingDecision
		err := rows.Scan(&d.ID, &d.PaymentIntentID, &d.RuleID, &d.ProviderID, &d.Reason, &d.Latency, &d.CreatedAt)
		if err != nil {
			return nil, err
		}
		decisions = append(decisions, d)
	}

	return decisions, rows.Err()
}

// SaveWebhookEvent persists a webhook event.
func (s *PostgresStore) SaveEvent(ctx context.Context, event *domain.WebhookEvent) error {
	query := `
		INSERT INTO webhook_events (id, provider_id, event_type, provider_event_id, payload, status, attempts, created_at)
		VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
	`
	_, err := s.pool.Exec(ctx, query,
		event.ID, event.ProviderID, event.EventType, event.ProviderEventID,
		event.Payload, event.Status, event.Attempts, event.CreatedAt,
	)
	return err
}

// GetEventByProviderID retrieves a webhook event by provider event ID.
func (s *PostgresStore) GetEventByProviderID(ctx context.Context, providerID, providerEventID string) (*domain.WebhookEvent, error) {
	query := `
		SELECT id, provider_id, event_type, provider_event_id, payload, status, attempts, created_at
		FROM webhook_events
		WHERE provider_id = $1 AND provider_event_id = $2
	`
	row := s.pool.QueryRow(ctx, query, providerID, providerEventID)

	var event domain.WebhookEvent
	err := row.Scan(
		&event.ID, &event.ProviderID, &event.EventType, &event.ProviderEventID,
		&event.Payload, &event.Status, &event.Attempts, &event.CreatedAt,
	)
	if err != nil {
		return nil, err
	}

	return &event, nil
}

// UpdateEventStatus updates the status of a webhook event.
func (s *PostgresStore) UpdateEventStatus(ctx context.Context, eventID uuid.UUID, status string, errMsg string) error {
	query := `UPDATE webhook_events SET status = $2, error = $3 WHERE id = $1`
	_, err := s.pool.Exec(ctx, query, eventID, status, errMsg)
	return err
}

// InMemoryStore provides an in-memory implementation for testing and development.
type InMemoryStore struct {
	mu               sync.RWMutex
	paymentIntents   map[uuid.UUID]*domain.PaymentIntent
	paymentAttempts  map[uuid.UUID]*domain.PaymentAttempt
	refunds          map[uuid.UUID]*domain.Refund
	routingRules     map[uuid.UUID]*domain.RoutingRule
	routingDecisions map[uuid.UUID]*domain.RoutingDecision
	webhookEvents    map[uuid.UUID]*domain.WebhookEvent
}

// NewInMemoryStore creates a new in-memory store.
func NewInMemoryStore() *InMemoryStore {
	return &InMemoryStore{
		paymentIntents:   make(map[uuid.UUID]*domain.PaymentIntent),
		paymentAttempts:  make(map[uuid.UUID]*domain.PaymentAttempt),
		refunds:          make(map[uuid.UUID]*domain.Refund),
		routingRules:     make(map[uuid.UUID]*domain.RoutingRule),
		routingDecisions: make(map[uuid.UUID]*domain.RoutingDecision),
		webhookEvents:    make(map[uuid.UUID]*domain.WebhookEvent),
	}
}

// CreatePaymentIntent stores a payment intent in memory.
func (s *InMemoryStore) CreatePaymentIntent(_ context.Context, intent *domain.PaymentIntent) error {
	s.mu.Lock()
	defer s.mu.Unlock()
	s.paymentIntents[intent.ID] = intent
	return nil
}

// GetPaymentIntent retrieves a payment intent from memory.
func (s *InMemoryStore) GetPaymentIntent(_ context.Context, id uuid.UUID) (*domain.PaymentIntent, error) {
	s.mu.RLock()
	defer s.mu.RUnlock()
	intent, ok := s.paymentIntents[id]
	if !ok {
		return nil, domain.ErrPaymentNotFound
	}
	return intent, nil
}

// GetPaymentIntentByIdempotencyKey finds a payment intent by idempotency key.
func (s *InMemoryStore) GetPaymentIntentByIdempotencyKey(_ context.Context, merchantID uuid.UUID, key string) (*domain.PaymentIntent, error) {
	s.mu.RLock()
	defer s.mu.RUnlock()
	for _, intent := range s.paymentIntents {
		if intent.MerchantID == merchantID && intent.IdempotencyKey == key {
			return intent, nil
		}
	}
	return nil, domain.ErrPaymentNotFound
}

// UpdatePaymentIntent updates a payment intent in memory.
func (s *InMemoryStore) UpdatePaymentIntent(_ context.Context, intent *domain.PaymentIntent) error {
	s.mu.Lock()
	defer s.mu.Unlock()
	s.paymentIntents[intent.ID] = intent
	return nil
}

// GetPaymentIntentByProviderTxn finds a payment intent by provider transaction ID.
func (s *InMemoryStore) GetPaymentIntentByProviderTxn(_ context.Context, providerID, transactionID string) (*domain.PaymentIntent, error) {
	s.mu.RLock()
	defer s.mu.RUnlock()
	for _, attempt := range s.paymentAttempts {
		if attempt.ProviderID == providerID && attempt.ProviderTransactionID == transactionID {
			intent, ok := s.paymentIntents[attempt.PaymentIntentID]
			if ok {
				return intent, nil
			}
		}
	}
	return nil, domain.ErrPaymentNotFound
}

// UpdatePaymentIntentStatus updates only the status.
func (s *InMemoryStore) UpdatePaymentIntentStatus(_ context.Context, intentID uuid.UUID, status domain.PaymentStatus) error {
	s.mu.Lock()
	defer s.mu.Unlock()
	intent, ok := s.paymentIntents[intentID]
	if !ok {
		return domain.ErrPaymentNotFound
	}
	intent.Status = status
	return nil
}

// CreatePaymentAttempt stores a payment attempt in memory.
func (s *InMemoryStore) CreatePaymentAttempt(_ context.Context, attempt *domain.PaymentAttempt) error {
	s.mu.Lock()
	defer s.mu.Unlock()
	s.paymentAttempts[attempt.ID] = attempt
	return nil
}

// GetLatestSuccessfulAttempt retrieves the most recent successful payment attempt for an intent.
func (s *InMemoryStore) GetLatestSuccessfulAttempt(_ context.Context, intentID uuid.UUID) (*domain.PaymentAttempt, error) {
	s.mu.RLock()
	defer s.mu.RUnlock()
	var latest *domain.PaymentAttempt
	for _, attempt := range s.paymentAttempts {
		if attempt.PaymentIntentID == intentID && attempt.Status == domain.AttemptStatusSucceeded {
			if latest == nil || attempt.CreatedAt.After(latest.CreatedAt) {
				latest = attempt
			}
		}
	}
	if latest == nil {
		return nil, fmt.Errorf("no successful payment attempt found for intent %s", intentID)
	}
	return latest, nil
}

// CreateRefund stores a refund in memory.
func (s *InMemoryStore) CreateRefund(_ context.Context, refund *domain.Refund) error {
	s.mu.Lock()
	defer s.mu.Unlock()
	s.refunds[refund.ID] = refund
	return nil
}

// GetRefund retrieves a refund from memory.
func (s *InMemoryStore) GetRefund(_ context.Context, id uuid.UUID) (*domain.Refund, error) {
	s.mu.RLock()
	defer s.mu.RUnlock()
	refund, ok := s.refunds[id]
	if !ok {
		return nil, fmt.Errorf("refund not found")
	}
	return refund, nil
}

// SaveRoutingDecision stores a routing decision in memory.
func (s *InMemoryStore) SaveRoutingDecision(_ context.Context, decision *domain.RoutingDecision) error {
	s.mu.Lock()
	defer s.mu.Unlock()
	s.routingDecisions[decision.ID] = decision
	return nil
}

// GetRoutingRules retrieves routing rules for a merchant.
func (s *InMemoryStore) GetRoutingRules(_ context.Context, merchantID uuid.UUID) ([]domain.RoutingRule, error) {
	s.mu.RLock()
	defer s.mu.RUnlock()
	var rules []domain.RoutingRule
	for _, rule := range s.routingRules {
		if rule.MerchantID == merchantID && rule.IsActive {
			rules = append(rules, *rule)
		}
	}
	return rules, nil
}

// CreateRoutingRule stores a routing rule in memory.
func (s *InMemoryStore) CreateRoutingRule(_ context.Context, rule *domain.RoutingRule) error {
	s.mu.Lock()
	defer s.mu.Unlock()
	s.routingRules[rule.ID] = rule
	return nil
}

// GetRoutingDecisions retrieves recent routing decisions for a merchant.
func (s *InMemoryStore) GetRoutingDecisions(_ context.Context, merchantID uuid.UUID, limit int) ([]domain.RoutingDecision, error) {
	s.mu.RLock()
	defer s.mu.RUnlock()
	var decisions []domain.RoutingDecision
	for _, d := range s.routingDecisions {
		intent, ok := s.paymentIntents[d.PaymentIntentID]
		if ok && intent.MerchantID == merchantID {
			decisions = append(decisions, *d)
		}
		if len(decisions) >= limit {
			break
		}
	}
	return decisions, nil
}

// SaveEvent stores a webhook event in memory.
func (s *InMemoryStore) SaveEvent(_ context.Context, event *domain.WebhookEvent) error {
	s.mu.Lock()
	defer s.mu.Unlock()
	s.webhookEvents[event.ID] = event
	return nil
}

// GetEventByProviderID retrieves a webhook event by provider event ID.
func (s *InMemoryStore) GetEventByProviderID(_ context.Context, providerID, providerEventID string) (*domain.WebhookEvent, error) {
	s.mu.RLock()
	defer s.mu.RUnlock()
	for _, event := range s.webhookEvents {
		if event.ProviderID == providerID && event.ProviderEventID == providerEventID {
			return event, nil
		}
	}
	return nil, fmt.Errorf("event not found")
}

// UpdateEventStatus updates the status of a webhook event.
func (s *InMemoryStore) UpdateEventStatus(_ context.Context, eventID uuid.UUID, status string, errMsg string) error {
	s.mu.Lock()
	defer s.mu.Unlock()
	event, ok := s.webhookEvents[eventID]
	if !ok {
		return fmt.Errorf("event not found")
	}
	event.Status = status
	event.Error = errMsg
	return nil
}
