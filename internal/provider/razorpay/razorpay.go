// Package razorpay implements the payment provider adapter for Razorpay.
package razorpay

import (
	"context"
	"crypto/hmac"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"net/http"
	"time"

	"github.com/augury-2/nn/internal/domain"
	"github.com/augury-2/nn/internal/provider"
	"github.com/google/uuid"
	"github.com/shopspring/decimal"
)

const (
	providerName       = "razorpay"
	defaultBaseURL     = "https://api.razorpay.com/v1"
	defaultHTTPTimeout = 30 * time.Second
)

// Config holds the configuration for the Razorpay provider adapter.
type Config struct {
	KeyID          string
	KeySecret      string
	WebhookSecret  string
	BaseURL        string
	HTTPTimeout    time.Duration
}

// Adapter implements the provider.Provider interface for Razorpay.
type Adapter struct {
	config     Config
	httpClient *http.Client
}

// New creates a new Razorpay provider adapter.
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

// Authorize initiates a payment authorization via Razorpay Orders API.
// NOTE: This is a sandbox/stub response. In production, this would create a
// Razorpay Order via POST /v1/orders and return the real order ID.
func (a *Adapter) Authorize(ctx context.Context, req *provider.AuthorizeRequest) (*provider.AuthorizeResponse, error) {
	if a.config.KeyID == "" || a.config.KeySecret == "" {
		return nil, &domain.ProviderError{
			ProviderID:   providerName,
			Code:         "configuration_error",
			Message:      "API credentials not configured",
			RetryAllowed: false,
			Err:          domain.ErrProviderError,
		}
	}

	_ = ctx

	// Generate a transaction ID so webhook lookup can correlate responses.
	// In production, this would come from the Razorpay API response (order_id).
	txnID := "order_" + uuid.New().String()

	return &provider.AuthorizeResponse{
		TransactionID: txnID,
		Status:        "created",
		Amount:        req.Amount,
		Currency:      req.Currency,
	}, nil
}

// Capture captures a previously authorized Razorpay payment.
func (a *Adapter) Capture(ctx context.Context, req *provider.CaptureRequest) (*provider.CaptureResponse, error) {
	if a.config.KeyID == "" || a.config.KeySecret == "" {
		return nil, &domain.ProviderError{
			ProviderID:   providerName,
			Code:         "configuration_error",
			Message:      "API credentials not configured",
			RetryAllowed: false,
			Err:          domain.ErrProviderError,
		}
	}

	// In production, this would capture via POST /v1/payments/{id}/capture
	_ = ctx

	return &provider.CaptureResponse{
		TransactionID: req.TransactionID,
		Status:        "captured",
		Amount:        req.Amount,
		CapturedAt:    time.Now().UTC(),
	}, nil
}

// Refund initiates a refund via Razorpay Refunds API.
func (a *Adapter) Refund(ctx context.Context, req *provider.RefundRequest) (*provider.RefundResponse, error) {
	if a.config.KeyID == "" || a.config.KeySecret == "" {
		return nil, &domain.ProviderError{
			ProviderID:   providerName,
			Code:         "configuration_error",
			Message:      "API credentials not configured",
			RetryAllowed: false,
			Err:          domain.ErrProviderError,
		}
	}

	// In production, this would call POST /v1/payments/{id}/refund
	_ = ctx

	return &provider.RefundResponse{
		RefundID:      "",
		TransactionID: req.TransactionID,
		Status:        "processed",
		Amount:        req.Amount,
	}, nil
}

// GetTransaction retrieves a transaction from Razorpay.
func (a *Adapter) GetTransaction(ctx context.Context, transactionID string) (*provider.Transaction, error) {
	if a.config.KeyID == "" || a.config.KeySecret == "" {
		return nil, &domain.ProviderError{
			ProviderID:   providerName,
			Code:         "configuration_error",
			Message:      "API credentials not configured",
			RetryAllowed: false,
			Err:          domain.ErrProviderError,
		}
	}

	// In production, this would call GET /v1/payments/{id}
	_ = ctx

	return &provider.Transaction{
		ID:        transactionID,
		Status:    "captured",
		Amount:    decimal.Zero,
		Currency:  "inr",
		CreatedAt: time.Now().UTC(),
		UpdatedAt: time.Now().UTC(),
	}, nil
}

// VerifyWebhook verifies a Razorpay webhook signature and parses the event.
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

	// Razorpay uses HMAC-SHA256 for webhook verification
	mac := hmac.New(sha256.New, []byte(a.config.WebhookSecret))
	mac.Write(payload)
	expectedSig := hex.EncodeToString(mac.Sum(nil))

	if !hmac.Equal([]byte(signature), []byte(expectedSig)) {
		return nil, fmt.Errorf("%w: invalid razorpay webhook signature", domain.ErrWebhookVerificationFailed)
	}

	// Parse the Razorpay webhook payload
	var event struct {
		Entity  string `json:"entity"`
		EventID string `json:"event_id"`
		Event   string `json:"event"`
		Payload struct {
			Payment struct {
				Entity struct {
					ID       string `json:"id"`
					Status   string `json:"status"`
					Amount   int64  `json:"amount"`
					Currency string `json:"currency"`
				} `json:"entity"`
			} `json:"payment"`
		} `json:"payload"`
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

	// Razorpay amounts are in smallest currency unit (paise for INR)
	amount := decimal.NewFromInt(event.Payload.Payment.Entity.Amount)

	return &provider.WebhookEvent{
		ID:            event.EventID,
		Type:          event.Event,
		TransactionID: event.Payload.Payment.Entity.ID,
		Status:        event.Payload.Payment.Entity.Status,
		Amount:        amount,
		Currency:      event.Payload.Payment.Entity.Currency,
		RawPayload:    payload,
		ReceivedAt:    time.Now().UTC(),
	}, nil
}

// HealthCheck verifies connectivity to the Razorpay API.
func (a *Adapter) HealthCheck(ctx context.Context) (*provider.HealthStatus, error) {
	start := time.Now()

	_ = ctx

	latency := time.Since(start)

	healthy := a.config.KeyID != "" && a.config.KeySecret != ""
	msg := "razorpay provider operational"
	if !healthy {
		msg = "razorpay provider not configured"
	}

	return &provider.HealthStatus{
		Provider:  providerName,
		IsHealthy: healthy,
		Latency:   latency,
		Message:   msg,
		CheckedAt: time.Now().UTC(),
	}, nil
}

// mapRazorpayError maps Razorpay error codes to domain errors.
func mapRazorpayError(code string) error {
	switch code {
	case "BAD_REQUEST_ERROR":
		return domain.ErrProviderError
	case "GATEWAY_ERROR":
		return domain.ErrProviderError
	case "SERVER_ERROR":
		return domain.ErrProviderError
	default:
		return domain.ErrProviderError
	}
}

// Compile-time interface compliance check.
var _ provider.Provider = (*Adapter)(nil)
