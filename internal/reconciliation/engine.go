// Package reconciliation implements the reconciliation engine that matches
// PAYOS payment records against provider settlement data.
package reconciliation

import (
	"context"
	"time"

	"github.com/google/uuid"
)

// MatchStatus categorizes the outcome of reconciling a transaction.
type MatchStatus string

const (
	// StatusMatched indicates the PAYOS record and provider settlement match exactly.
	StatusMatched MatchStatus = "matched"

	// StatusUnmatched indicates no matching record was found.
	StatusUnmatched MatchStatus = "unmatched"

	// StatusDuplicate indicates a duplicate settlement entry was detected.
	StatusDuplicate MatchStatus = "duplicate"

	// StatusPartialSettlement indicates the provider settled a different amount.
	StatusPartialSettlement MatchStatus = "partial_settlement"

	// StatusFeeMismatch indicates the fee amounts do not match expected values.
	StatusFeeMismatch MatchStatus = "fee_mismatch"

	// StatusRefundMismatch indicates a refund amount discrepancy.
	StatusRefundMismatch MatchStatus = "refund_mismatch"

	// StatusMissingTransaction indicates a PAYOS record with no provider settlement.
	StatusMissingTransaction MatchStatus = "missing_transaction"

	// StatusUnexpectedTransaction indicates a provider settlement with no PAYOS record.
	StatusUnexpectedTransaction MatchStatus = "unexpected_transaction"
)

// PaymentRecord represents a PAYOS internal payment record for reconciliation.
type PaymentRecord struct {
	ID                uuid.UUID
	ProviderReference string
	Amount            int64
	Fee               int64
	Net               int64
	Currency          string
	Status            string
	CreatedAt         time.Time
}

// SettlementLine represents a single line item from a provider settlement.
type SettlementLine struct {
	ID                uuid.UUID
	SettlementID      uuid.UUID
	PaymentID         *uuid.UUID
	ProviderReference string
	Type              string
	Amount            int64
	Fee               int64
	Net               int64
	Currency          string
}

// ReconciliationRecord represents the result of reconciling a single transaction.
type ReconciliationRecord struct {
	ID             uuid.UUID
	SettlementID   uuid.UUID
	PaymentID      *uuid.UUID
	Status         MatchStatus
	PayosAmount    int64
	ProviderAmount int64
	Difference     int64
	Details        string
	CreatedAt      time.Time
}

// ReconciliationResult contains the complete result of a reconciliation run.
type ReconciliationResult struct {
	SettlementID uuid.UUID
	TotalLines   int
	Records      []ReconciliationRecord
	Summary      ReconciliationSummary
}

// ReconciliationSummary provides aggregate counts for each match category.
type ReconciliationSummary struct {
	Matched              int
	Unmatched            int
	Duplicate            int
	PartialSettlement    int
	FeeMismatch          int
	RefundMismatch       int
	MissingTransaction   int
	UnexpectedTransaction int
}

// DataSource provides access to payment and settlement data for reconciliation.
type DataSource interface {
	// GetSettlementLines returns all line items for a settlement.
	GetSettlementLines(ctx context.Context, settlementID uuid.UUID) ([]SettlementLine, error)

	// GetPaymentsBySettlement returns all PAYOS payment records expected in a settlement.
	GetPaymentsBySettlement(ctx context.Context, settlementID uuid.UUID) ([]PaymentRecord, error)

	// GetPaymentByReference retrieves a payment by its provider reference.
	GetPaymentByReference(ctx context.Context, providerReference string) (*PaymentRecord, error)

	// GetPaymentByID retrieves a payment by its ID.
	GetPaymentByID(ctx context.Context, paymentID uuid.UUID) (*PaymentRecord, error)

	// SaveReconciliationRecords persists the reconciliation results.
	SaveReconciliationRecords(ctx context.Context, records []ReconciliationRecord) error
}

// Engine performs reconciliation between PAYOS records and provider settlement data.
type Engine struct {
	dataSource DataSource
	matcher    *Matcher
}

// NewEngine creates a new reconciliation engine.
func NewEngine(dataSource DataSource) *Engine {
	return &Engine{
		dataSource: dataSource,
		matcher:    NewMatcher(),
	}
}

// Reconcile processes a settlement and matches each line against PAYOS records.
// It returns a comprehensive result with categorized matches.
func (e *Engine) Reconcile(ctx context.Context, settlementID uuid.UUID) (*ReconciliationResult, error) {
	// Fetch settlement lines from the provider
	settlementLines, err := e.dataSource.GetSettlementLines(ctx, settlementID)
	if err != nil {
		return nil, err
	}

	// Fetch PAYOS payment records expected in this settlement
	paymentRecords, err := e.dataSource.GetPaymentsBySettlement(ctx, settlementID)
	if err != nil {
		return nil, err
	}

	// Build lookup maps for matching
	paymentsByRef := make(map[string]*PaymentRecord, len(paymentRecords))
	paymentsByID := make(map[uuid.UUID]*PaymentRecord, len(paymentRecords))
	matchedPayments := make(map[uuid.UUID]bool)

	for i := range paymentRecords {
		p := &paymentRecords[i]
		if p.ProviderReference != "" {
			paymentsByRef[p.ProviderReference] = p
		}
		paymentsByID[p.ID] = p
	}

	// Detect duplicates in settlement lines
	duplicates := e.matcher.DetectDuplicates(settlementLines)

	result := &ReconciliationResult{
		SettlementID: settlementID,
		TotalLines:   len(settlementLines),
		Records:      make([]ReconciliationRecord, 0, len(settlementLines)),
	}

	now := time.Now().UTC()

	// Process each settlement line
	for _, line := range settlementLines {
		record := ReconciliationRecord{
			ID:             uuid.New(),
			SettlementID:   settlementID,
			ProviderAmount: line.Amount,
			CreatedAt:      now,
		}

		// Check if this is a duplicate
		if duplicates[line.ProviderReference] > 1 {
			record.Status = StatusDuplicate
			record.Details = "duplicate settlement entry detected"
			result.Records = append(result.Records, record)
			result.Summary.Duplicate++
			continue
		}

		// Try to match by reference
		var matchedPayment *PaymentRecord
		if line.ProviderReference != "" {
			matchedPayment = e.matcher.MatchByReference(line.ProviderReference, paymentsByRef)
		}

		// If no reference match and payment_id is set, try by ID
		if matchedPayment == nil && line.PaymentID != nil {
			if p, ok := paymentsByID[*line.PaymentID]; ok {
				matchedPayment = p
			}
		}

		// If still no match, try by amount
		if matchedPayment == nil {
			matchedPayment = e.matcher.MatchByAmount(line.Amount, line.Currency, paymentRecords, matchedPayments)
		}

		if matchedPayment == nil {
			// No matching PAYOS record found
			record.Status = StatusUnexpectedTransaction
			record.Details = "provider settlement line with no matching PAYOS record"
			result.Records = append(result.Records, record)
			result.Summary.UnexpectedTransaction++
			continue
		}

		// We have a match - categorize it
		record.PaymentID = &matchedPayment.ID
		record.PayosAmount = matchedPayment.Amount
		matchedPayments[matchedPayment.ID] = true

		// Check for refund type mismatch
		if line.Type == "refund" {
			if matchedPayment.Status != "refunded" && matchedPayment.Status != "partially_refunded" {
				record.Status = StatusRefundMismatch
				record.Difference = matchedPayment.Amount - line.Amount
				record.Details = "refund in settlement but payment not marked as refunded"
				result.Records = append(result.Records, record)
				result.Summary.RefundMismatch++
				continue
			}
		}

		// Check amounts
		diff := matchedPayment.Amount - line.Amount
		if diff == 0 {
			// Exact match
			record.Status = StatusMatched
			record.Difference = 0
			result.Records = append(result.Records, record)
			result.Summary.Matched++
		} else if line.Fee != 0 && matchedPayment.Amount == line.Amount+line.Fee {
			// Fee mismatch - amounts differ only by fees
			record.Status = StatusFeeMismatch
			record.Difference = diff
			record.Details = "amount difference matches fee amount"
			result.Records = append(result.Records, record)
			result.Summary.FeeMismatch++
		} else {
			// Partial settlement
			record.Status = StatusPartialSettlement
			record.Difference = diff
			record.Details = "provider settled different amount than expected"
			result.Records = append(result.Records, record)
			result.Summary.PartialSettlement++
		}
	}

	// Check for PAYOS records not present in settlement (missing transactions)
	for _, payment := range paymentRecords {
		if !matchedPayments[payment.ID] {
			record := ReconciliationRecord{
				ID:           uuid.New(),
				SettlementID: settlementID,
				PaymentID:    &payment.ID,
				Status:       StatusMissingTransaction,
				PayosAmount:  payment.Amount,
				Difference:   payment.Amount,
				Details:      "PAYOS record with no matching provider settlement line",
				CreatedAt:    now,
			}
			result.Records = append(result.Records, record)
			result.Summary.MissingTransaction++
		}
	}

	// Recalculate unmatched count (unexpected + missing)
	result.Summary.Unmatched = result.Summary.MissingTransaction + result.Summary.UnexpectedTransaction

	// Persist results
	if len(result.Records) > 0 {
		if err := e.dataSource.SaveReconciliationRecords(ctx, result.Records); err != nil {
			return nil, err
		}
	}

	return result, nil
}
