package domain

import "errors"

// Domain errors for the PAYOS payment orchestration platform.
var (
	// ErrInvalidTransition indicates an illegal payment state transition was attempted.
	ErrInvalidTransition = errors.New("invalid state transition")

	// ErrDuplicatePayment indicates a payment with the same idempotency key already exists.
	ErrDuplicatePayment = errors.New("duplicate payment")

	// ErrProviderError indicates an error returned by the payment provider.
	ErrProviderError = errors.New("provider error")

	// ErrIdempotencyConflict indicates the idempotency key was used with different parameters.
	ErrIdempotencyConflict = errors.New("idempotency conflict: same key used with different parameters")

	// ErrInsufficientFunds indicates the customer has insufficient funds.
	ErrInsufficientFunds = errors.New("insufficient funds")

	// ErrRefundExceedsCapture indicates the refund amount exceeds the captured amount.
	ErrRefundExceedsCapture = errors.New("refund amount exceeds captured amount")

	// ErrPaymentNotFound indicates the requested payment was not found.
	ErrPaymentNotFound = errors.New("payment not found")

	// ErrProviderNotFound indicates the requested provider was not found or is not active.
	ErrProviderNotFound = errors.New("provider not found")

	// ErrRoutingFailed indicates no suitable provider could be found for the payment.
	ErrRoutingFailed = errors.New("routing failed: no suitable provider available")

	// ErrWebhookVerificationFailed indicates the webhook signature verification failed.
	ErrWebhookVerificationFailed = errors.New("webhook signature verification failed")
)

// ProviderError wraps a provider-specific error with additional context.
type ProviderError struct {
	ProviderID   string
	Code         string
	Message      string
	RetryAllowed bool
	Err          error
}

func (e *ProviderError) Error() string {
	return "provider " + e.ProviderID + ": " + e.Code + " - " + e.Message
}

func (e *ProviderError) Unwrap() error {
	return e.Err
}
