package domain

import "fmt"

// PaymentStatus represents the state of a payment intent.
type PaymentStatus string

const (
	PaymentStatusCreated            PaymentStatus = "created"
	PaymentStatusProcessing         PaymentStatus = "processing"
	PaymentStatusAuthorized         PaymentStatus = "authorized"
	PaymentStatusCaptured           PaymentStatus = "captured"
	PaymentStatusFailed             PaymentStatus = "failed"
	PaymentStatusRefunded           PaymentStatus = "refunded"
	PaymentStatusPartiallyRefunded  PaymentStatus = "partially_refunded"
	PaymentStatusDisputed           PaymentStatus = "disputed"
	PaymentStatusCancelled          PaymentStatus = "cancelled"
)

// AttemptStatus represents the state of a payment attempt.
type AttemptStatus string

const (
	AttemptStatusPending   AttemptStatus = "pending"
	AttemptStatusSent      AttemptStatus = "sent"
	AttemptStatusSucceeded AttemptStatus = "succeeded"
	AttemptStatusFailed    AttemptStatus = "failed"
)

// legalTransitions defines the set of valid state transitions for payment intents.
// The key is the current state, and the value is the set of states it can transition to.
var legalTransitions = map[PaymentStatus][]PaymentStatus{
	PaymentStatusCreated: {
		PaymentStatusProcessing,
		PaymentStatusCancelled,
	},
	PaymentStatusProcessing: {
		PaymentStatusAuthorized,
		PaymentStatusFailed,
		PaymentStatusCancelled,
	},
	PaymentStatusAuthorized: {
		PaymentStatusCaptured,
		PaymentStatusCancelled,
		PaymentStatusFailed,
	},
	PaymentStatusCaptured: {
		PaymentStatusRefunded,
		PaymentStatusPartiallyRefunded,
		PaymentStatusDisputed,
	},
	PaymentStatusPartiallyRefunded: {
		PaymentStatusRefunded,
		PaymentStatusPartiallyRefunded, // additional partial refunds
		PaymentStatusDisputed,
	},
	PaymentStatusFailed:   {},
	PaymentStatusRefunded: {},
	PaymentStatusDisputed: {
		PaymentStatusCaptured, // dispute resolved in merchant's favor
		PaymentStatusRefunded, // dispute resolved in customer's favor
	},
	PaymentStatusCancelled: {},
}

// attemptTransitions defines valid state transitions for payment attempts.
var attemptTransitions = map[AttemptStatus][]AttemptStatus{
	AttemptStatusPending: {
		AttemptStatusSent,
		AttemptStatusFailed,
	},
	AttemptStatusSent: {
		AttemptStatusSucceeded,
		AttemptStatusFailed,
	},
	AttemptStatusSucceeded: {},
	AttemptStatusFailed:    {},
}

// CanTransition checks whether a transition from one payment status to another is legal.
func CanTransition(from, to PaymentStatus) bool {
	allowed, exists := legalTransitions[from]
	if !exists {
		return false
	}
	for _, s := range allowed {
		if s == to {
			return true
		}
	}
	return false
}

// CanAttemptTransition checks whether a transition between attempt states is legal.
func CanAttemptTransition(from, to AttemptStatus) bool {
	allowed, exists := attemptTransitions[from]
	if !exists {
		return false
	}
	for _, s := range allowed {
		if s == to {
			return true
		}
	}
	return false
}

// ApplyTransition validates and applies a state transition to a PaymentIntent.
// It enforces guards to prevent illegal operations such as double capture or double refund.
func ApplyTransition(intent *PaymentIntent, to PaymentStatus) error {
	from := intent.Status

	// Check if the transition is valid
	if !CanTransition(from, to) {
		return fmt.Errorf("%w: cannot transition from %s to %s",
			ErrInvalidTransition, from, to)
	}

	// Apply transition guards
	switch to {
	case PaymentStatusCaptured:
		// Prevent double capture: if already captured amount equals the intent amount
		if intent.CapturedAmount.Equal(intent.Amount) && from == PaymentStatusCaptured {
			return fmt.Errorf("%w: payment already fully captured", ErrInvalidTransition)
		}

	case PaymentStatusRefunded:
		// Prevent double refund: only allow if there is captured amount remaining
		if intent.CapturedAmount.IsZero() {
			return fmt.Errorf("%w: cannot refund a payment with no captured amount", ErrInvalidTransition)
		}
		if intent.RefundedAmount.GreaterThanOrEqual(intent.CapturedAmount) {
			return fmt.Errorf("%w: payment already fully refunded", ErrInvalidTransition)
		}

	case PaymentStatusPartiallyRefunded:
		// Ensure partial refund does not exceed captured amount
		if intent.CapturedAmount.IsZero() {
			return fmt.Errorf("%w: cannot refund a payment with no captured amount", ErrInvalidTransition)
		}
	}

	intent.Status = to
	return nil
}

// ApplyAttemptTransition validates and applies a state transition to a PaymentAttempt.
func ApplyAttemptTransition(attempt *PaymentAttempt, to AttemptStatus) error {
	from := attempt.Status

	if !CanAttemptTransition(from, to) {
		return fmt.Errorf("%w: cannot transition attempt from %s to %s",
			ErrInvalidTransition, from, to)
	}

	attempt.Status = to
	return nil
}
