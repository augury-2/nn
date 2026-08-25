// Package domain defines core domain types for the PAYOS payment orchestration platform.
package domain

import (
	"time"

	"github.com/google/uuid"
	"github.com/shopspring/decimal"
)

// Organization represents a top-level business entity.
type Organization struct {
	ID        uuid.UUID `json:"id"`
	Name      string    `json:"name"`
	Status    string    `json:"status"`
	CreatedAt time.Time `json:"created_at"`
	UpdatedAt time.Time `json:"updated_at"`
}

// Merchant represents a merchant under an organization.
type Merchant struct {
	ID             uuid.UUID `json:"id"`
	OrganizationID uuid.UUID `json:"organization_id"`
	Name           string    `json:"name"`
	Status         string    `json:"status"`
	WebhookURL     string    `json:"webhook_url"`
	CreatedAt      time.Time `json:"created_at"`
	UpdatedAt      time.Time `json:"updated_at"`
}

// User represents a user with access to the system.
type User struct {
	ID             uuid.UUID `json:"id"`
	OrganizationID uuid.UUID `json:"organization_id"`
	Email          string    `json:"email"`
	Name           string    `json:"name"`
	Role           string    `json:"role"`
	Status         string    `json:"status"`
	CreatedAt      time.Time `json:"created_at"`
	UpdatedAt      time.Time `json:"updated_at"`
}

// APIKey represents an API key used for authenticating merchant requests.
type APIKey struct {
	ID         uuid.UUID  `json:"id"`
	MerchantID uuid.UUID  `json:"merchant_id"`
	KeyHash    string     `json:"-"`
	KeyPrefix  string     `json:"key_prefix"`
	Name       string     `json:"name"`
	Scopes     []string   `json:"scopes"`
	ExpiresAt  *time.Time `json:"expires_at"`
	LastUsedAt *time.Time `json:"last_used_at"`
	Status     string     `json:"status"`
	CreatedAt  time.Time  `json:"created_at"`
}

// Customer represents an end customer making a payment.
type Customer struct {
	ID         uuid.UUID         `json:"id"`
	MerchantID uuid.UUID         `json:"merchant_id"`
	ExternalID string            `json:"external_id"`
	Email      string            `json:"email"`
	Name       string            `json:"name"`
	Phone      string            `json:"phone"`
	Metadata   map[string]string `json:"metadata"`
	CreatedAt  time.Time         `json:"created_at"`
	UpdatedAt  time.Time         `json:"updated_at"`
}

// PaymentMethod represents a stored payment method for a customer.
type PaymentMethod struct {
	ID         uuid.UUID         `json:"id"`
	CustomerID uuid.UUID         `json:"customer_id"`
	Type       string            `json:"type"`
	Provider   string            `json:"provider"`
	Token      string            `json:"-"`
	Last4      string            `json:"last4"`
	ExpiryYear int               `json:"expiry_year"`
	ExpiryMon  int               `json:"expiry_month"`
	Metadata   map[string]string `json:"metadata"`
	IsDefault  bool              `json:"is_default"`
	Status     string            `json:"status"`
	CreatedAt  time.Time         `json:"created_at"`
	UpdatedAt  time.Time         `json:"updated_at"`
}

// PaymentIntent represents the intent to collect a payment from a customer.
type PaymentIntent struct {
	ID              uuid.UUID         `json:"id"`
	MerchantID      uuid.UUID         `json:"merchant_id"`
	CustomerID      *uuid.UUID        `json:"customer_id,omitempty"`
	IdempotencyKey  string            `json:"idempotency_key"`
	Amount          decimal.Decimal   `json:"amount"`
	Currency        string            `json:"currency"`
	Description     string            `json:"description"`
	Status          PaymentStatus     `json:"status"`
	PaymentMethodID *uuid.UUID        `json:"payment_method_id,omitempty"`
	Metadata        map[string]string `json:"metadata"`
	CapturedAmount  decimal.Decimal   `json:"captured_amount"`
	RefundedAmount  decimal.Decimal   `json:"refunded_amount"`
	CreatedAt       time.Time         `json:"created_at"`
	UpdatedAt       time.Time         `json:"updated_at"`
}

// PaymentAttempt represents a single attempt to process a payment through a provider.
type PaymentAttempt struct {
	ID                    uuid.UUID      `json:"id"`
	PaymentIntentID       uuid.UUID      `json:"payment_intent_id"`
	ProviderID            string         `json:"provider_id"`
	ProviderTransactionID string         `json:"provider_transaction_id"`
	Status                AttemptStatus  `json:"status"`
	Amount                decimal.Decimal `json:"amount"`
	Currency              string         `json:"currency"`
	ErrorCode             string         `json:"error_code,omitempty"`
	ErrorMessage          string         `json:"error_message,omitempty"`
	Latency               time.Duration  `json:"latency"`
	CreatedAt             time.Time      `json:"created_at"`
	UpdatedAt             time.Time      `json:"updated_at"`
}

// Payment represents a successful payment that has been authorized/captured.
type Payment struct {
	ID              uuid.UUID       `json:"id"`
	PaymentIntentID uuid.UUID       `json:"payment_intent_id"`
	MerchantID      uuid.UUID       `json:"merchant_id"`
	ProviderID      string          `json:"provider_id"`
	Amount          decimal.Decimal `json:"amount"`
	Currency        string          `json:"currency"`
	Status          PaymentStatus   `json:"status"`
	CapturedAt      *time.Time      `json:"captured_at,omitempty"`
	CreatedAt       time.Time       `json:"created_at"`
	UpdatedAt       time.Time       `json:"updated_at"`
}

// Refund represents a refund against a captured payment.
type Refund struct {
	ID              uuid.UUID       `json:"id"`
	PaymentID       uuid.UUID       `json:"payment_id"`
	PaymentIntentID uuid.UUID       `json:"payment_intent_id"`
	MerchantID      uuid.UUID       `json:"merchant_id"`
	Amount          decimal.Decimal `json:"amount"`
	Currency        string          `json:"currency"`
	Reason          string          `json:"reason"`
	Status          string          `json:"status"`
	ProviderRefundID string         `json:"provider_refund_id"`
	IdempotencyKey  string          `json:"idempotency_key"`
	CreatedAt       time.Time       `json:"created_at"`
	UpdatedAt       time.Time       `json:"updated_at"`
}

// Dispute represents a payment dispute/chargeback.
type Dispute struct {
	ID           uuid.UUID       `json:"id"`
	PaymentID    uuid.UUID       `json:"payment_id"`
	MerchantID   uuid.UUID       `json:"merchant_id"`
	Amount       decimal.Decimal `json:"amount"`
	Currency     string          `json:"currency"`
	Reason       string          `json:"reason"`
	Status       string          `json:"status"`
	ProviderID   string          `json:"provider_id"`
	EvidenceDue  *time.Time      `json:"evidence_due,omitempty"`
	ResolvedAt   *time.Time      `json:"resolved_at,omitempty"`
	CreatedAt    time.Time       `json:"created_at"`
	UpdatedAt    time.Time       `json:"updated_at"`
}

// Provider represents a payment provider configuration.
type Provider struct {
	ID          string            `json:"id"`
	Name        string            `json:"name"`
	Type        string            `json:"type"`
	Status      string            `json:"status"`
	Priority    int               `json:"priority"`
	Countries   []string          `json:"countries"`
	Currencies  []string          `json:"currencies"`
	Config      map[string]string `json:"config"`
	CreatedAt   time.Time         `json:"created_at"`
	UpdatedAt   time.Time         `json:"updated_at"`
}

// ProviderAccount represents a merchant's account with a specific provider.
type ProviderAccount struct {
	ID         uuid.UUID         `json:"id"`
	MerchantID uuid.UUID         `json:"merchant_id"`
	ProviderID string            `json:"provider_id"`
	AccountID  string            `json:"account_id"`
	Status     string            `json:"status"`
	Config     map[string]string `json:"config"`
	CreatedAt  time.Time         `json:"created_at"`
	UpdatedAt  time.Time         `json:"updated_at"`
}

// ProviderTransaction represents a transaction record from a provider.
type ProviderTransaction struct {
	ID                    uuid.UUID       `json:"id"`
	PaymentAttemptID      uuid.UUID       `json:"payment_attempt_id"`
	ProviderID            string          `json:"provider_id"`
	ProviderTransactionID string          `json:"provider_transaction_id"`
	Type                  string          `json:"type"`
	Amount                decimal.Decimal `json:"amount"`
	Currency              string          `json:"currency"`
	Status                string          `json:"status"`
	RawResponse           []byte          `json:"raw_response"`
	CreatedAt             time.Time       `json:"created_at"`
}

// RoutingRule defines a rule for routing payments to providers.
type RoutingRule struct {
	ID         uuid.UUID       `json:"id"`
	MerchantID uuid.UUID       `json:"merchant_id"`
	Name       string          `json:"name"`
	Priority   int             `json:"priority"`
	Type       RoutingRuleType `json:"type"`
	Conditions []RuleCondition `json:"conditions"`
	Action     RuleAction      `json:"action"`
	IsActive   bool            `json:"is_active"`
	CreatedAt  time.Time       `json:"created_at"`
	UpdatedAt  time.Time       `json:"updated_at"`
}

// RoutingRuleType defines the type of routing rule.
type RoutingRuleType string

const (
	RuleTypePercentageSplit  RoutingRuleType = "percentage_split"
	RuleTypePriorityList     RoutingRuleType = "priority_list"
	RuleTypeConditionalRoute RoutingRuleType = "conditional_route"
	RuleTypeFallbackChain    RoutingRuleType = "fallback_chain"
)

// RuleCondition defines a condition that must be met for a rule to apply.
type RuleCondition struct {
	Field    string `json:"field"`
	Operator string `json:"operator"`
	Value    string `json:"value"`
}

// RuleAction defines the action to take when a rule matches.
type RuleAction struct {
	Type       string              `json:"type"`
	ProviderID string              `json:"provider_id,omitempty"`
	Providers  []WeightedProvider  `json:"providers,omitempty"`
	Fallbacks  []string            `json:"fallbacks,omitempty"`
}

// WeightedProvider defines a provider with a routing weight.
type WeightedProvider struct {
	ProviderID string `json:"provider_id"`
	Weight     int    `json:"weight"`
}

// RoutingDecision records which provider was selected for a payment and why.
type RoutingDecision struct {
	ID              uuid.UUID `json:"id"`
	PaymentIntentID uuid.UUID `json:"payment_intent_id"`
	RuleID          uuid.UUID `json:"rule_id"`
	ProviderID      string    `json:"provider_id"`
	Reason          string    `json:"reason"`
	Latency         time.Duration `json:"latency"`
	CreatedAt       time.Time `json:"created_at"`
}

// WebhookEvent represents an event received from a payment provider via webhook.
type WebhookEvent struct {
	ID              uuid.UUID         `json:"id"`
	ProviderID      string            `json:"provider_id"`
	EventType       string            `json:"event_type"`
	ProviderEventID string            `json:"provider_event_id"`
	Payload         []byte            `json:"payload"`
	Status          string            `json:"status"`
	ProcessedAt     *time.Time        `json:"processed_at,omitempty"`
	Error           string            `json:"error,omitempty"`
	Attempts        int               `json:"attempts"`
	Metadata        map[string]string `json:"metadata"`
	CreatedAt       time.Time         `json:"created_at"`
}

// EventLog is a general purpose event log for auditing and replaying.
type EventLog struct {
	ID        uuid.UUID         `json:"id"`
	Type      string            `json:"type"`
	EntityID  uuid.UUID         `json:"entity_id"`
	Action    string            `json:"action"`
	Data      map[string]string `json:"data"`
	CreatedAt time.Time         `json:"created_at"`
}

// Settlement represents a settlement batch from a provider.
type Settlement struct {
	ID           uuid.UUID       `json:"id"`
	MerchantID   uuid.UUID       `json:"merchant_id"`
	ProviderID   string          `json:"provider_id"`
	Amount       decimal.Decimal `json:"amount"`
	Currency     string          `json:"currency"`
	Status       string          `json:"status"`
	PaymentCount int             `json:"payment_count"`
	PeriodStart  time.Time       `json:"period_start"`
	PeriodEnd    time.Time       `json:"period_end"`
	SettledAt    *time.Time      `json:"settled_at,omitempty"`
	CreatedAt    time.Time       `json:"created_at"`
}

// ReconciliationRecord represents an entry in the reconciliation process.
type ReconciliationRecord struct {
	ID             uuid.UUID       `json:"id"`
	PaymentID      uuid.UUID       `json:"payment_id"`
	SettlementID   uuid.UUID       `json:"settlement_id"`
	ProviderID     string          `json:"provider_id"`
	ExpectedAmount decimal.Decimal `json:"expected_amount"`
	ActualAmount   decimal.Decimal `json:"actual_amount"`
	Status         string          `json:"status"`
	Discrepancy    decimal.Decimal `json:"discrepancy"`
	ResolvedAt     *time.Time      `json:"resolved_at,omitempty"`
	CreatedAt      time.Time       `json:"created_at"`
}

// RiskEvent represents a risk-related event for fraud detection.
type RiskEvent struct {
	ID             uuid.UUID         `json:"id"`
	PaymentIntentID uuid.UUID        `json:"payment_intent_id"`
	MerchantID     uuid.UUID         `json:"merchant_id"`
	RiskScore      float64           `json:"risk_score"`
	RiskLevel      string            `json:"risk_level"`
	Signals        map[string]string `json:"signals"`
	Decision       string            `json:"decision"`
	CreatedAt      time.Time         `json:"created_at"`
}

// LedgerAccount represents an account in the double-entry ledger.
type LedgerAccount struct {
	ID         uuid.UUID       `json:"id"`
	MerchantID uuid.UUID       `json:"merchant_id"`
	Name       string          `json:"name"`
	Type       string          `json:"type"`
	Currency   string          `json:"currency"`
	Balance    decimal.Decimal `json:"balance"`
	Status     string          `json:"status"`
	CreatedAt  time.Time       `json:"created_at"`
	UpdatedAt  time.Time       `json:"updated_at"`
}

// JournalEntry represents a journal entry in the double-entry ledger.
type JournalEntry struct {
	ID              uuid.UUID       `json:"id"`
	MerchantID      uuid.UUID       `json:"merchant_id"`
	PaymentIntentID *uuid.UUID      `json:"payment_intent_id,omitempty"`
	Description     string          `json:"description"`
	Amount          decimal.Decimal `json:"amount"`
	Currency        string          `json:"currency"`
	Lines           []JournalLine   `json:"lines"`
	PostedAt        time.Time       `json:"posted_at"`
	CreatedAt       time.Time       `json:"created_at"`
}

// JournalLine represents a single debit or credit line in a journal entry.
type JournalLine struct {
	ID             uuid.UUID       `json:"id"`
	JournalEntryID uuid.UUID       `json:"journal_entry_id"`
	AccountID      uuid.UUID       `json:"account_id"`
	Type           string          `json:"type"` // "debit" or "credit"
	Amount         decimal.Decimal `json:"amount"`
	Currency       string          `json:"currency"`
}

// AuditLog represents an audit trail entry.
type AuditLog struct {
	ID         uuid.UUID         `json:"id"`
	UserID     *uuid.UUID        `json:"user_id,omitempty"`
	MerchantID uuid.UUID         `json:"merchant_id"`
	Action     string            `json:"action"`
	EntityType string            `json:"entity_type"`
	EntityID   uuid.UUID         `json:"entity_id"`
	Changes    map[string]string `json:"changes"`
	IPAddress  string            `json:"ip_address"`
	UserAgent  string            `json:"user_agent"`
	CreatedAt  time.Time         `json:"created_at"`
}
