package reconciliation

import (
	"github.com/google/uuid"
)

// Matcher implements transaction matching algorithms for reconciliation.
type Matcher struct{}

// NewMatcher creates a new transaction matcher.
func NewMatcher() *Matcher {
	return &Matcher{}
}

// MatchByReference performs an exact match on provider reference.
// This is the primary and most reliable matching strategy.
func (m *Matcher) MatchByReference(providerReference string, paymentsByRef map[string]*PaymentRecord) *PaymentRecord {
	if providerReference == "" {
		return nil
	}
	return paymentsByRef[providerReference]
}

// MatchByAmount matches a settlement line to a payment by amount and currency
// when the provider reference is missing or does not match.
// It selects the first unmatched payment with the same amount and currency.
func (m *Matcher) MatchByAmount(amount int64, currency string, payments []PaymentRecord, alreadyMatched map[uuid.UUID]bool) *PaymentRecord {
	for i := range payments {
		p := &payments[i]
		if alreadyMatched[p.ID] {
			continue
		}
		if p.Amount == amount && p.Currency == currency {
			return p
		}
	}
	return nil
}

// MatchByAmountRange matches a settlement line to a payment by approximate amount,
// allowing for small differences due to fees or currency conversion.
// tolerance is expressed in the same units as the amounts (smallest currency unit).
func (m *Matcher) MatchByAmountRange(amount int64, currency string, tolerance int64, payments []PaymentRecord, alreadyMatched map[uuid.UUID]bool) *PaymentRecord {
	for i := range payments {
		p := &payments[i]
		if alreadyMatched[p.ID] {
			continue
		}
		if p.Currency != currency {
			continue
		}
		diff := p.Amount - amount
		if diff < 0 {
			diff = -diff
		}
		if diff <= tolerance {
			return p
		}
	}
	return nil
}

// DetectDuplicates identifies duplicate settlement entries based on provider reference.
// Returns a map of provider reference to occurrence count.
func (m *Matcher) DetectDuplicates(lines []SettlementLine) map[string]int {
	refCount := make(map[string]int)
	for _, line := range lines {
		if line.ProviderReference != "" {
			refCount[line.ProviderReference]++
		}
	}
	return refCount
}

// DetectDuplicatesByAmountAndDate identifies potential duplicates where the same
// amount appears multiple times for the same payment type within the settlement.
func (m *Matcher) DetectDuplicatesByAmountAndDate(lines []SettlementLine) [][]SettlementLine {
	type key struct {
		Amount   int64
		Currency string
		Type     string
	}

	groups := make(map[key][]SettlementLine)
	for _, line := range lines {
		k := key{Amount: line.Amount, Currency: line.Currency, Type: line.Type}
		groups[k] = append(groups[k], line)
	}

	var duplicates [][]SettlementLine
	for _, group := range groups {
		if len(group) > 1 {
			duplicates = append(duplicates, group)
		}
	}
	return duplicates
}
