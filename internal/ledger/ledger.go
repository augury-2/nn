package ledger

import (
	"context"
	"errors"
	"sync"
	"time"

	"github.com/google/uuid"
)

// Common errors for the ledger system.
var (
	// ErrUnbalancedEntry indicates that debits do not equal credits in a journal entry.
	ErrUnbalancedEntry = errors.New("unbalanced journal entry: total debits must equal total credits")

	// ErrEmptyEntry indicates a journal entry has no lines.
	ErrEmptyEntry = errors.New("journal entry must have at least one line")

	// ErrInvalidAmount indicates an amount is zero or negative.
	ErrInvalidAmount = errors.New("amount must be greater than zero")

	// ErrInvalidLineType indicates an invalid line type (must be debit or credit).
	ErrInvalidLineType = errors.New("line type must be 'debit' or 'credit'")

	// ErrAccountNotFound indicates the specified ledger account does not exist.
	ErrAccountNotFound = errors.New("ledger account not found")

	// ErrDuplicateAccount indicates an account with the same name/currency already exists.
	ErrDuplicateAccount = errors.New("duplicate ledger account")
)

// LineType represents whether a journal line is a debit or credit.
type LineType string

const (
	Debit  LineType = "debit"
	Credit LineType = "credit"
)

// LedgerAccount represents an account in the double-entry ledger.
type LedgerAccount struct {
	ID         uuid.UUID   `json:"id"`
	MerchantID uuid.UUID   `json:"merchant_id"`
	Name       string      `json:"name"`
	Type       AccountType `json:"type"`
	Currency   string      `json:"currency"`
	Balance    int64       `json:"balance"`
	CreatedAt  time.Time   `json:"created_at"`
}

// JournalEntry represents a complete journal entry with balanced lines.
type JournalEntry struct {
	ID            uuid.UUID     `json:"id"`
	ReferenceType string        `json:"reference_type"`
	ReferenceID   uuid.UUID     `json:"reference_id"`
	Description   string        `json:"description"`
	Lines         []JournalLine `json:"lines"`
	CreatedAt     time.Time     `json:"created_at"`
}

// JournalLine represents a single debit or credit in a journal entry.
type JournalLine struct {
	ID             uuid.UUID `json:"id"`
	JournalEntryID uuid.UUID `json:"journal_entry_id"`
	AccountID      uuid.UUID `json:"account_id"`
	Amount         int64     `json:"amount"`
	Type           LineType  `json:"type"`
	Currency       string    `json:"currency"`
	CreatedAt      time.Time `json:"created_at"`
}

// JournalEntryRequest is the input for creating a new journal entry.
type JournalEntryRequest struct {
	ReferenceType string              `json:"reference_type"`
	ReferenceID   uuid.UUID           `json:"reference_id"`
	Description   string              `json:"description"`
	Lines         []JournalLineRequest `json:"lines"`
}

// JournalLineRequest is the input for a single line in a journal entry.
type JournalLineRequest struct {
	AccountID uuid.UUID `json:"account_id"`
	Amount    int64     `json:"amount"`
	Type      LineType  `json:"type"`
	Currency  string    `json:"currency"`
}

// EntryFilter provides filtering options for querying journal entries.
type EntryFilter struct {
	ReferenceType string
	ReferenceID   *uuid.UUID
	Limit         int
	Offset        int
}

// Store defines the persistence interface for the ledger.
type Store interface {
	CreateAccount(ctx context.Context, account *LedgerAccount) error
	GetAccount(ctx context.Context, accountID uuid.UUID) (*LedgerAccount, error)
	GetAccountByName(ctx context.Context, merchantID uuid.UUID, name, currency string) (*LedgerAccount, error)
	UpdateBalance(ctx context.Context, accountID uuid.UUID, delta int64) error
	SaveEntry(ctx context.Context, entry *JournalEntry) error
	// SaveEntryWithBalances atomically persists a journal entry and updates all
	// affected account balances in a single transaction. The deltas map contains
	// accountID -> balance delta pairs. Implementations must ensure that either
	// all writes succeed or none do (all-or-nothing semantics).
	SaveEntryWithBalances(ctx context.Context, entry *JournalEntry, deltas map[uuid.UUID]int64) error
	GetEntries(ctx context.Context, accountID uuid.UUID, filter EntryFilter) ([]JournalEntry, error)
}

// Ledger implements a double-entry bookkeeping system.
// It ensures that every transaction is balanced (debits = credits) and
// that balances are only mutated through journal entries.
type Ledger struct {
	store Store
	mu    sync.Mutex
}

// New creates a new Ledger instance with the given store.
func New(store Store) *Ledger {
	return &Ledger{
		store: store,
	}
}

// CreateAccount creates a new ledger account for a merchant.
func (l *Ledger) CreateAccount(ctx context.Context, merchantID uuid.UUID, name string, accountType AccountType, currency string) (*LedgerAccount, error) {
	account := &LedgerAccount{
		ID:         uuid.New(),
		MerchantID: merchantID,
		Name:       name,
		Type:       accountType,
		Currency:   currency,
		Balance:    0,
		CreatedAt:  time.Now().UTC(),
	}

	if err := l.store.CreateAccount(ctx, account); err != nil {
		return nil, err
	}

	return account, nil
}

// RecordEntry creates a new journal entry, validating that debits equal credits.
// This is the only way to mutate account balances - enforcing double-entry principles.
func (l *Ledger) RecordEntry(ctx context.Context, req JournalEntryRequest) (*JournalEntry, error) {
	// Validate the entry has lines
	if len(req.Lines) == 0 {
		return nil, ErrEmptyEntry
	}

	// Validate each line and calculate totals
	var totalDebits, totalCredits int64
	for _, line := range req.Lines {
		if line.Amount <= 0 {
			return nil, ErrInvalidAmount
		}
		if line.Type != Debit && line.Type != Credit {
			return nil, ErrInvalidLineType
		}
		if line.Type == Debit {
			totalDebits += line.Amount
		} else {
			totalCredits += line.Amount
		}
	}

	// Enforce double-entry: debits must equal credits
	if totalDebits != totalCredits {
		return nil, ErrUnbalancedEntry
	}

	// Create the journal entry
	entryID := uuid.New()
	now := time.Now().UTC()

	entry := &JournalEntry{
		ID:            entryID,
		ReferenceType: req.ReferenceType,
		ReferenceID:   req.ReferenceID,
		Description:   req.Description,
		Lines:         make([]JournalLine, 0, len(req.Lines)),
		CreatedAt:     now,
	}

	// Lock to ensure atomic balance updates within this process.
	l.mu.Lock()
	defer l.mu.Unlock()

	// Verify all accounts exist and create journal lines
	for _, lineReq := range req.Lines {
		_, err := l.store.GetAccount(ctx, lineReq.AccountID)
		if err != nil {
			return nil, ErrAccountNotFound
		}

		line := JournalLine{
			ID:             uuid.New(),
			JournalEntryID: entryID,
			AccountID:      lineReq.AccountID,
			Amount:         lineReq.Amount,
			Type:           lineReq.Type,
			Currency:       lineReq.Currency,
			CreatedAt:      now,
		}
		entry.Lines = append(entry.Lines, line)
	}

	// Calculate balance deltas for each account
	deltas := make(map[uuid.UUID]int64, len(entry.Lines))
	for _, line := range entry.Lines {
		delta := line.Amount
		if line.Type == Credit {
			delta = -delta
		}
		deltas[line.AccountID] += delta
	}

	// Persist the entry and update balances atomically.
	// This ensures that a crash between SaveEntry and balance updates
	// cannot leave the ledger in an inconsistent state.
	if err := l.store.SaveEntryWithBalances(ctx, entry, deltas); err != nil {
		return nil, err
	}

	return entry, nil
}

// GetBalance returns the current balance of a ledger account.
func (l *Ledger) GetBalance(ctx context.Context, accountID uuid.UUID) (int64, error) {
	account, err := l.store.GetAccount(ctx, accountID)
	if err != nil {
		return 0, ErrAccountNotFound
	}
	return account.Balance, nil
}

// GetEntries returns journal entries for a given account with optional filtering.
func (l *Ledger) GetEntries(ctx context.Context, accountID uuid.UUID, filter EntryFilter) ([]JournalEntry, error) {
	// Verify the account exists
	_, err := l.store.GetAccount(ctx, accountID)
	if err != nil {
		return nil, ErrAccountNotFound
	}
	return l.store.GetEntries(ctx, accountID, filter)
}
