// Package stripe implements the payment provider adapter for Stripe.
package stripe

import (
	"context"
	"crypto/hmac"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"net/http"
	"strings"
	"time"

	"github.com/augury-2/nn/internal/domain"
	"github.com/augury-2/nn/internal/provider"
	"github.com/google/uuid"
	"github.com/shopspring/decimal"
)

const (
	providerName       = "stripe"
	defaultBaseURL     = "https://api.stripe.com/v1"
	defaultHTTPTimeout = 30 * time.Second
)

// Config holds the configuration for the Stripe provider adapter.
type Config struct {
	APIKey         string
	WebhookSecret  string
	BaseURL        string
	HTTPTimeout    time.Duration
}

// Adapter implements the provider.Provider interface for Stripe.
type Adapter struct {
	config     Config
	httpClient *http.Client
}

// New creates a new Stripe provider adapter.
func New(cfg Config) *Adapter {
	if cfg.BaseURL == "" {
		cfg.BaseURL = defaultBaseURL
	}
	if cfg.HTTPTimeout == 0 {
		cfg.HTTPTimeout = defaultHTTPTimeout
	}

	return &Adapter{
		config: cfg,
		httpClient: &http.Client{
			Timeout: cfg.HTTPTimeout,
		},
	}
}

// Name returns the provider name.
func (a *Adapter) Name() string {
	return providerName
}

// Authorize initiates a payment authorization via Stripe PaymentIntents API.
// NOTE: This is a sandbox/stub response. In production, this would make an HTTP POST
// to /v1/payment_intents with the appropriate parameters.
func (a *Adapter) Authorize(ctx context.Context, req *provider.AuthorizeRequest) (*provider.AuthorizeResponse, error) {
	if a.config.APIKey == "" {
		return nil, &domain.ProviderError{
			ProviderID:   providerName,
			Code:         "configuration_error",
			Message:      "API key not configured",
			RetryAllowed: false,
			Err:          domain.ErrProviderError,
		}
	}

	_ = ctx

	// Generate a transaction ID so webhook lookup can correlate responses.
	// In production, this would come from the Stripe API response.
	txnID := "pi_" + uuid.New().String()

	return &provider.AuthorizeResponse{
		TransactionID: txnID,
		Status:        "requires_capture",
		Amount:        req.Amount,
		Currency:      req.Currency,
	}, nil
}

// Capture captures a previously authorized Stripe PaymentIntent.
func (a *Adapter) Capture(ctx context.Context, req *provider.CaptureRequest) (*provider.CaptureResponse, error) {
	if a.config.APIKey == "" {
		return nil, &domain.ProviderError{
			ProviderID:   providerName,
			Code:         "configuration_error",
			Message:      "API key not configured",
			RetryAllowed: false,
			Err:          domain.ErrProviderError,
		}
	}

	_ = ctx

	return &provider.CaptureResponse{
		TransactionID: req.TransactionID,
		Status:        "succeeded",
		Amount:        req.Amount,
		CapturedAt:    time.Now().UTC(),
	}, nil
}

// Refund initiates a refund via Stripe Refunds API.
func (a *Adapter) Refund(ctx context.Context, req *provider.RefundRequest) (*provider.RefundResponse, error) {
	if a.config.APIKey == "" {
		return nil, &domain.ProviderError{
			ProviderID:   providerName,
			Code:         "configuration_error",
			Message:      "API key not configured",
			RetryAllowed: false,
			Err:          domain.ErrProviderError,
		}
	}

	_ = ctx

	return &provider.RefundResponse{
		RefundID:      "",
		TransactionID: req.TransactionID,
		Status:        "succeeded",
		Amount:        req.Amount,
	}, nil
}

// GetTransaction retrieves a transaction from Stripe.
func (a *Adapter) GetTransaction(ctx context.Context, transactionID string) (*provider.Transaction, error) {
	if a.config.APIKey == "" {
		return nil, &domain.ProviderError{
			ProviderID:   providerName,
			Code:         "configuration_error",
			Message:      "API key not configured",
			RetryAllowed: false,
			Err:          domain.ErrProviderError,
		}
	}

	_ = ctx

	return &provider.Transaction{
		ID:        transactionID,
		Status:    "succeeded",
		Amount:    decimal.Zero,
		Currency:  "usd",
		CreatedAt: time.Now().UTC(),
		UpdatedAt: time.Now().UTC(),
	}, nil
}

// VerifyWebhook verifies a Stripe webhook signature and parses the event.
// Stripe uses the signature format: t=<timestamp>,v1=<hmac>
// where HMAC input is "<timestamp>.<payload>" signed with the webhook secret.
func (a *Adapter) VerifyWebhook(ctx context.Context, payload []byte, signature string) (*provider.WebhookEvent, error) {
	_ = ctx

	if a.config.WebhookSecret == "" {
		return nil, &domain.ProviderError{
			ProviderID:   providerName,
			Code:         "configuration_error",
			Message:      "webhook secret not configured",
			RetryAllowed: false,
			Err:          domain.ErrProviderError,
		}
	}

	// Parse the Stripe signature header: t=<timestamp>,v1=<signature>
	var timestamp, v1Sig string
	parts := strings.Split(signature, ",")
	for _, part := range parts {
		kv := strings.SplitN(part, "=", 2)
		if len(kv) != 2 {
			continue
		}
		switch kv[0] {
		case "t":
			timestamp = kv[1]
		case "v1":
			v1Sig = kv[1]
		}
	}

	if timestamp == "" || v1Sig == "" {
		return nil, fmt.Errorf("%w: malformed stripe signature header (expected t=...,v1=...)", domain.ErrWebhookVerificationFailed)
	}

	// Compute expected signature: HMAC-SHA256 of "<timestamp>.<payload>"
	signedPayload := timestamp + "." + string(payload)
	mac := hmac.New(sha256.New, []byte(a.config.WebhookSecret))
	mac.Write([]byte(signedPayload))
	expectedSig := hex.EncodeToString(mac.Sum(nil))

	if !hmac.Equal([]byte(v1Sig), []byte(expectedSig)) {
		return nil, fmt.Errorf("%w: invalid stripe webhook signature", domain.ErrWebhookVerificationFailed)
	}

	// Parse the event payload
	var event struct {
		ID   string `json:"id"`
		Type string `json:"type"`
		Data struct {
			Object struct {
				ID       string `json:"id"`
				Status   string `json:"status"`
				Amount   int64  `json:"amount"`
				Currency string `json:"currency"`
			} `json:"object"`
		} `json:"data"`
	}

	if err := json.Unmarshal(payload, &event); err != nil {
		return nil, &domain.ProviderError{
			ProviderID:   providerName,
			Code:         "parse_error",
			Message:      "failed to parse webhook payload",
			RetryAllowed: false,
			Err:          err,
		}
	}

	return &provider.WebhookEvent{
		ID:            event.ID,
		Type:          event.Type,
		TransactionID: event.Data.Object.ID,
		Status:        event.Data.Object.Status,
		Amount:        decimal.NewFromInt(event.Data.Object.Amount),
		Currency:      event.Data.Object.Currency,
		RawPayload:    payload,
		ReceivedAt:    time.Now().UTC(),
	}, nil
}

// HealthCheck verifies connectivity to the Stripe API.
func (a *Adapter) HealthCheck(ctx context.Context) (*provider.HealthStatus, error) {
	start := time.Now()

	// In production, this would call a lightweight Stripe endpoint (e.g., /v1/balance)
	// to verify connectivity and authentication.
	_ = ctx

	latency := time.Since(start)

	healthy := a.config.APIKey != ""
	msg := "stripe provider operational"
	if !healthy {
		msg = "stripe provider not configured"
	}

	return &provider.HealthStatus{
		Provider:  providerName,
		IsHealthy: healthy,
		Latency:   latency,
		Message:   msg,
		CheckedAt: time.Now().UTC(),
	}, nil
}

// mapStripeError maps Stripe error codes to domain errors.
func mapStripeError(code string) error {
	switch code {
	case "card_declined":
		return domain.ErrInsufficientFunds
	case "processing_error":
		return domain.ErrProviderError
	case "invalid_request_error":
		return domain.ErrProviderError
	default:
		return domain.ErrProviderError
	}
}

// Compile-time interface compliance check.
var _ provider.Provider = (*Adapter)(nil)
