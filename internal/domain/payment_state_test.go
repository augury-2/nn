package domain

import (
	"testing"

	"github.com/shopspring/decimal"
)

func TestValidTransitions(t *testing.T) {
	tests := []struct {
		name string
		from PaymentStatus
		to   PaymentStatus
	}{
		{"created to processing", PaymentStatusCreated, PaymentStatusProcessing},
		{"created to cancelled", PaymentStatusCreated, PaymentStatusCancelled},
		{"processing to authorized", PaymentStatusProcessing, PaymentStatusAuthorized},
		{"processing to failed", PaymentStatusProcessing, PaymentStatusFailed},
		{"processing to cancelled", PaymentStatusProcessing, PaymentStatusCancelled},
		{"authorized to captured", PaymentStatusAuthorized, PaymentStatusCaptured},
		{"authorized to cancelled", PaymentStatusAuthorized, PaymentStatusCancelled},
		{"authorized to failed", PaymentStatusAuthorized, PaymentStatusFailed},
		{"captured to refunded", PaymentStatusCaptured, PaymentStatusRefunded},
		{"captured to partially_refunded", PaymentStatusCaptured, PaymentStatusPartiallyRefunded},
		{"captured to disputed", PaymentStatusCaptured, PaymentStatusDisputed},
		{"partially_refunded to refunded", PaymentStatusPartiallyRefunded, PaymentStatusRefunded},
		{"partially_refunded to partially_refunded", PaymentStatusPartiallyRefunded, PaymentStatusPartiallyRefunded},
		{"partially_refunded to disputed", PaymentStatusPartiallyRefunded, PaymentStatusDisputed},
		{"disputed to captured", PaymentStatusDisputed, PaymentStatusCaptured},
		{"disputed to refunded", PaymentStatusDisputed, PaymentStatusRefunded},
	}

	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			if !CanTransition(tt.from, tt.to) {
				t.Errorf("CanTransition(%s, %s) = false, want true", tt.from, tt.to)
			}
		})
	}
}

func TestInvalidTransitions(t *testing.T) {
	tests := []struct {
		name string
		from PaymentStatus
		to   PaymentStatus
	}{
		{"created to captured", PaymentStatusCreated, PaymentStatusCaptured},
		{"created to refunded", PaymentStatusCreated, PaymentStatusRefunded},
		{"created to authorized", PaymentStatusCreated, PaymentStatusAuthorized},
		{"processing to captured", PaymentStatusProcessing, PaymentStatusCaptured},
		{"processing to refunded", PaymentStatusProcessing, PaymentStatusRefunded},
		{"authorized to refunded", PaymentStatusAuthorized, PaymentStatusRefunded},
		{"authorized to processing", PaymentStatusAuthorized, PaymentStatusProcessing},
		{"captured to created", PaymentStatusCaptured, PaymentStatusCreated},
		{"captured to processing", PaymentStatusCaptured, PaymentStatusProcessing},
		{"captured to authorized", PaymentStatusCaptured, PaymentStatusAuthorized},
		{"captured to cancelled", PaymentStatusCaptured, PaymentStatusCancelled},
		{"failed to captured", PaymentStatusFailed, PaymentStatusCaptured},
		{"failed to processing", PaymentStatusFailed, PaymentStatusProcessing},
		{"failed to refunded", PaymentStatusFailed, PaymentStatusRefunded},
		{"refunded to captured", PaymentStatusRefunded, PaymentStatusCaptured},
		{"refunded to processing", PaymentStatusRefunded, PaymentStatusProcessing},
		{"cancelled to processing", PaymentStatusCancelled, PaymentStatusProcessing},
		{"cancelled to captured", PaymentStatusCancelled, PaymentStatusCaptured},
	}

	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			if CanTransition(tt.from, tt.to) {
				t.Errorf("CanTransition(%s, %s) = true, want false", tt.from, tt.to)
			}
		})
	}
}

func TestDoubleCapturePrevention(t *testing.T) {
	// An intent that is already captured should not be able to transition to captured again
	intent := &PaymentIntent{
		Status:         PaymentStatusCaptured,
		Amount:         decimal.NewFromInt(10000),
		CapturedAmount: decimal.NewFromInt(10000),
		RefundedAmount: decimal.Zero,
	}

	err := ApplyTransition(intent, PaymentStatusCaptured)
	if err == nil {
		t.Error("expected error for double capture, got nil")
	}

	// Captured should not be able to go back to captured (not in legalTransitions)
	if CanTransition(PaymentStatusCaptured, PaymentStatusCaptured) {
		t.Error("captured -> captured should not be a valid transition")
	}
}

func TestDoubleRefundPrevention(t *testing.T) {
	// An intent that is already fully refunded should not allow another refund
	intent := &PaymentIntent{
		Status:         PaymentStatusCaptured,
		Amount:         decimal.NewFromInt(10000),
		CapturedAmount: decimal.NewFromInt(10000),
		RefundedAmount: decimal.NewFromInt(10000),
	}

	err := ApplyTransition(intent, PaymentStatusRefunded)
	if err == nil {
		t.Error("expected error for double refund (already fully refunded), got nil")
	}
}

func TestRefundOnlyAfterCapture(t *testing.T) {
	// An intent that has never been captured (zero captured amount) cannot be refunded
	intent := &PaymentIntent{
		Status:         PaymentStatusCaptured,
		Amount:         decimal.NewFromInt(10000),
		CapturedAmount: decimal.Zero,
		RefundedAmount: decimal.Zero,
	}

	err := ApplyTransition(intent, PaymentStatusRefunded)
	if err == nil {
		t.Error("expected error for refund with zero captured amount, got nil")
	}

	// Trying to refund from authorized state (wrong state entirely)
	intent2 := &PaymentIntent{
		Status:         PaymentStatusAuthorized,
		Amount:         decimal.NewFromInt(10000),
		CapturedAmount: decimal.Zero,
		RefundedAmount: decimal.Zero,
	}

	err = ApplyTransition(intent2, PaymentStatusRefunded)
	if err == nil {
		t.Error("expected error for refund from authorized state, got nil")
	}
}

func TestFailedToRetryTransition(t *testing.T) {
	// Failed state is terminal - cannot transition to any other state
	failedTransitions := []PaymentStatus{
		PaymentStatusCreated,
		PaymentStatusProcessing,
		PaymentStatusAuthorized,
		PaymentStatusCaptured,
		PaymentStatusRefunded,
		PaymentStatusCancelled,
	}

	for _, target := range failedTransitions {
		if CanTransition(PaymentStatusFailed, target) {
			t.Errorf("failed -> %s should not be a valid transition", target)
		}
	}

	// However, processing -> failed is valid (retry mechanism goes through new attempt)
	if !CanTransition(PaymentStatusProcessing, PaymentStatusFailed) {
		t.Error("processing -> failed should be a valid transition")
	}
}

func TestApplyTransitionUpdatesStatus(t *testing.T) {
	intent := &PaymentIntent{
		Status:         PaymentStatusCreated,
		Amount:         decimal.NewFromInt(5000),
		CapturedAmount: decimal.Zero,
		RefundedAmount: decimal.Zero,
	}

	// Valid transition: created -> processing
	err := ApplyTransition(intent, PaymentStatusProcessing)
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	if intent.Status != PaymentStatusProcessing {
		t.Errorf("expected status %s, got %s", PaymentStatusProcessing, intent.Status)
	}

	// Valid transition: processing -> authorized
	err = ApplyTransition(intent, PaymentStatusAuthorized)
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	if intent.Status != PaymentStatusAuthorized {
		t.Errorf("expected status %s, got %s", PaymentStatusAuthorized, intent.Status)
	}
}

func TestAttemptValidTransitions(t *testing.T) {
	tests := []struct {
		name string
		from AttemptStatus
		to   AttemptStatus
	}{
		{"pending to sent", AttemptStatusPending, AttemptStatusSent},
		{"pending to failed", AttemptStatusPending, AttemptStatusFailed},
		{"sent to succeeded", AttemptStatusSent, AttemptStatusSucceeded},
		{"sent to failed", AttemptStatusSent, AttemptStatusFailed},
	}

	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			if !CanAttemptTransition(tt.from, tt.to) {
				t.Errorf("CanAttemptTransition(%s, %s) = false, want true", tt.from, tt.to)
			}
		})
	}
}

func TestAttemptInvalidTransitions(t *testing.T) {
	tests := []struct {
		name string
		from AttemptStatus
		to   AttemptStatus
	}{
		{"succeeded to failed", AttemptStatusSucceeded, AttemptStatusFailed},
		{"succeeded to pending", AttemptStatusSucceeded, AttemptStatusPending},
		{"failed to succeeded", AttemptStatusFailed, AttemptStatusSucceeded},
		{"failed to pending", AttemptStatusFailed, AttemptStatusPending},
		{"sent to pending", AttemptStatusSent, AttemptStatusPending},
	}

	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			if CanAttemptTransition(tt.from, tt.to) {
				t.Errorf("CanAttemptTransition(%s, %s) = true, want false", tt.from, tt.to)
			}
		})
	}
}

func TestPartialRefundAllowed(t *testing.T) {
	intent := &PaymentIntent{
		Status:         PaymentStatusCaptured,
		Amount:         decimal.NewFromInt(10000),
		CapturedAmount: decimal.NewFromInt(10000),
		RefundedAmount: decimal.NewFromInt(3000),
	}

	// Partial refund should be allowed when captured amount > refunded amount
	err := ApplyTransition(intent, PaymentStatusPartiallyRefunded)
	if err != nil {
		t.Fatalf("expected partial refund to succeed, got error: %v", err)
	}
	if intent.Status != PaymentStatusPartiallyRefunded {
		t.Errorf("expected status %s, got %s", PaymentStatusPartiallyRefunded, intent.Status)
	}
}
