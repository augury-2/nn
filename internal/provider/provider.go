// Package provider defines interfaces and types for payment provider adapters.
package provider

import (
	"context"
	"time"

	"github.com/shopspring/decimal"
)

// Provider defines the interface that all payment provider adapters must implement.
type Provider interface {
	// Name returns the unique identifier of the provider.
	Name() string

	// Authorize initiates an authorization hold on a payment method.
	Authorize(ctx context.Context, req *AuthorizeRequest) (*AuthorizeResponse, error)

	// Capture captures a previously authorized payment.
	Capture(ctx context.Context, req *CaptureRequest) (*CaptureResponse, error)

	// Refund initiates a refund for a captured payment.
	Refund(ctx context.Context, req *RefundRequest) (*RefundResponse, error)

	// GetTransaction retrieves the current state of a transaction from the provider.
	GetTransaction(ctx context.Context, transactionID string) (*Transaction, error)

	// VerifyWebhook verifies the authenticity of a webhook payload from the provider.
	VerifyWebhook(ctx context.Context, payload []byte, signature string) (*WebhookEvent, error)

	// HealthCheck checks whether the provider is operational.
	HealthCheck(ctx context.Context) (*HealthStatus, error)
}

// AuthorizeRequest contains the data needed to authorize a payment.
type AuthorizeRequest struct {
	IdempotencyKey  string            `json:"idempotency_key"`
	Amount          decimal.Decimal   `json:"amount"`
	Currency        string            `json:"currency"`
	PaymentMethodID string            `json:"payment_method_id"`
	CustomerID      string            `json:"customer_id"`
	Description     string            `json:"description"`
	Metadata        map[string]string `json:"metadata"`
	ReturnURL       string            `json:"return_url"`
}

// AuthorizeResponse contains the result of an authorization request.
type AuthorizeResponse struct {
	TransactionID string          `json:"transaction_id"`
	Status        string          `json:"status"`
	Amount        decimal.Decimal `json:"amount"`
	Currency      string          `json:"currency"`
	AuthCode      string          `json:"auth_code"`
	RawResponse   []byte          `json:"raw_response"`
}

// CaptureRequest contains the data needed to capture an authorized payment.
type CaptureRequest struct {
	TransactionID  string          `json:"transaction_id"`
	Amount         decimal.Decimal `json:"amount"`
	IdempotencyKey string          `json:"idempotency_key"`
}

// CaptureResponse contains the result of a capture request.
type CaptureResponse struct {
	TransactionID string          `json:"transaction_id"`
	Status        string          `json:"status"`
	Amount        decimal.Decimal `json:"amount"`
	Currency      string          `json:"currency"`
	CapturedAt    time.Time       `json:"captured_at"`
	RawResponse   []byte          `json:"raw_response"`
}

// RefundRequest contains the data needed to refund a payment.
type RefundRequest struct {
	TransactionID  string          `json:"transaction_id"`
	Amount         decimal.Decimal `json:"amount"`
	Reason         string          `json:"reason"`
	IdempotencyKey string          `json:"idempotency_key"`
}

// RefundResponse contains the result of a refund request.
type RefundResponse struct {
	RefundID      string          `json:"refund_id"`
	TransactionID string          `json:"transaction_id"`
	Status        string          `json:"status"`
	Amount        decimal.Decimal `json:"amount"`
	Currency      string          `json:"currency"`
	RawResponse   []byte          `json:"raw_response"`
}

// Transaction represents a transaction record from the provider.
type Transaction struct {
	ID        string          `json:"id"`
	Status    string          `json:"status"`
	Amount    decimal.Decimal `json:"amount"`
	Currency  string          `json:"currency"`
	CreatedAt time.Time       `json:"created_at"`
	UpdatedAt time.Time       `json:"updated_at"`
}

// WebhookEvent represents a parsed webhook event from a provider.
type WebhookEvent struct {
	ID            string            `json:"id"`
	Type          string            `json:"type"`
	TransactionID string            `json:"transaction_id"`
	Status        string            `json:"status"`
	Amount        decimal.Decimal   `json:"amount"`
	Currency      string            `json:"currency"`
	Metadata      map[string]string `json:"metadata"`
	RawPayload    []byte            `json:"raw_payload"`
	ReceivedAt    time.Time         `json:"received_at"`
}

// HealthStatus represents the health status of a provider.
type HealthStatus struct {
	Provider    string    `json:"provider"`
	IsHealthy   bool      `json:"is_healthy"`
	Latency     time.Duration `json:"latency"`
	Message     string    `json:"message"`
	CheckedAt   time.Time `json:"checked_at"`
}
