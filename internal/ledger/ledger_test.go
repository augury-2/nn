package ledger

import (
	"context"
	"errors"
	"sync"
	"testing"

	"github.com/google/uuid"
)

// memoryStore is an in-memory implementation of Store for testing.
type memoryStore struct {
	mu       sync.Mutex
	accounts map[uuid.UUID]*LedgerAccount
	entries  []JournalEntry
}

func newMemoryStore() *memoryStore {
	return &memoryStore{
		accounts: make(map[uuid.UUID]*LedgerAccount),
		entries:  make([]JournalEntry, 0),
	}
}

func (s *memoryStore) CreateAccount(_ context.Context, account *LedgerAccount) error {
	s.mu.Lock()
	defer s.mu.Unlock()

	// Check for duplicate
	for _, existing := range s.accounts {
		if existing.MerchantID == account.MerchantID && existing.Name == account.Name && existing.Currency == account.Currency {
			return ErrDuplicateAccount
		}
	}

	s.accounts[account.ID] = account
	return nil
}

func (s *memoryStore) GetAccount(_ context.Context, accountID uuid.UUID) (*LedgerAccount, error) {
	s.mu.Lock()
	defer s.mu.Unlock()

	if acct, ok := s.accounts[accountID]; ok {
		return acct, nil
	}
	return nil, ErrAccountNotFound
}

func (s *memoryStore) GetAccountByName(_ context.Context, merchantID uuid.UUID, name, currency string) (*LedgerAccount, error) {
	s.mu.Lock()
	defer s.mu.Unlock()

	for _, acct := range s.accounts {
		if acct.MerchantID == merchantID && acct.Name == name && acct.Currency == currency {
			return acct, nil
		}
	}
	return nil, ErrAccountNotFound
}

func (s *memoryStore) UpdateBalance(_ context.Context, accountID uuid.UUID, delta int64) error {
	s.mu.Lock()
	defer s.mu.Unlock()

	acct, ok := s.accounts[accountID]
	if !ok {
		return ErrAccountNotFound
	}
	acct.Balance += delta
	return nil
}

func (s *memoryStore) SaveEntry(_ context.Context, entry *JournalEntry) error {
	s.mu.Lock()
	defer s.mu.Unlock()

	s.entries = append(s.entries, *entry)
	return nil
}

// SaveEntryWithBalances atomically saves a journal entry and updates all account
// balances. In this in-memory implementation, the mutex provides atomicity.
func (s *memoryStore) SaveEntryWithBalances(_ context.Context, entry *JournalEntry, deltas map[uuid.UUID]int64) error {
	s.mu.Lock()
	defer s.mu.Unlock()

	// Verify all accounts exist before making any changes
	for accountID := range deltas {
		if _, ok := s.accounts[accountID]; !ok {
			return ErrAccountNotFound
		}
	}

	// Save entry
	s.entries = append(s.entries, *entry)

	// Apply balance deltas
	for accountID, delta := range deltas {
		s.accounts[accountID].Balance += delta
	}

	return nil
}

func (s *memoryStore) GetEntries(_ context.Context, accountID uuid.UUID, _ EntryFilter) ([]JournalEntry, error) {
	s.mu.Lock()
	defer s.mu.Unlock()

	var result []JournalEntry
	for _, entry := range s.entries {
		for _, line := range entry.Lines {
			if line.AccountID == accountID {
				result = append(result, entry)
				break
			}
		}
	}
	return result, nil
}

func TestDebitEqualsCreditEnforced(t *testing.T) {
	store := newMemoryStore()
	ledger := New(store)
	ctx := context.Background()
	merchantID := uuid.New()

	// Create two accounts
	debitAcct, err := ledger.CreateAccount(ctx, merchantID, "receivable", AccountTypeAsset, "USD")
	if err != nil {
		t.Fatalf("failed to create debit account: %v", err)
	}
	creditAcct, err := ledger.CreateAccount(ctx, merchantID, "payable", AccountTypeLiability, "USD")
	if err != nil {
		t.Fatalf("failed to create credit account: %v", err)
	}

	// Balanced entry should succeed
	req := JournalEntryRequest{
		ReferenceType: "payment",
		ReferenceID:   uuid.New(),
		Description:   "test payment",
		Lines: []JournalLineRequest{
			{AccountID: debitAcct.ID, Amount: 10000, Type: Debit, Currency: "USD"},
			{AccountID: creditAcct.ID, Amount: 10000, Type: Credit, Currency: "USD"},
		},
	}

	entry, err := ledger.RecordEntry(ctx, req)
	if err != nil {
		t.Fatalf("balanced entry should succeed, got error: %v", err)
	}
	if entry == nil {
		t.Fatal("expected entry, got nil")
	}
	if len(entry.Lines) != 2 {
		t.Errorf("expected 2 lines, got %d", len(entry.Lines))
	}
}

func TestUnbalancedEntryRejected(t *testing.T) {
	store := newMemoryStore()
	ledger := New(store)
	ctx := context.Background()
	merchantID := uuid.New()

	debitAcct, _ := ledger.CreateAccount(ctx, merchantID, "receivable", AccountTypeAsset, "USD")
	creditAcct, _ := ledger.CreateAccount(ctx, merchantID, "payable", AccountTypeLiability, "USD")

	// Unbalanced entry: debit 10000, credit 5000
	req := JournalEntryRequest{
		ReferenceType: "payment",
		ReferenceID:   uuid.New(),
		Description:   "unbalanced entry",
		Lines: []JournalLineRequest{
			{AccountID: debitAcct.ID, Amount: 10000, Type: Debit, Currency: "USD"},
			{AccountID: creditAcct.ID, Amount: 5000, Type: Credit, Currency: "USD"},
		},
	}

	_, err := ledger.RecordEntry(ctx, req)
	if err == nil {
		t.Fatal("expected error for unbalanced entry, got nil")
	}
	if !errors.Is(err, ErrUnbalancedEntry) {
		t.Errorf("expected ErrUnbalancedEntry, got %v", err)
	}
}

func TestBalanceCalculation(t *testing.T) {
	store := newMemoryStore()
	ledger := New(store)
	ctx := context.Background()
	merchantID := uuid.New()

	receivable, _ := ledger.CreateAccount(ctx, merchantID, "receivable", AccountTypeAsset, "USD")
	payable, _ := ledger.CreateAccount(ctx, merchantID, "payable", AccountTypeLiability, "USD")

	// Initial balances should be zero
	bal, err := ledger.GetBalance(ctx, receivable.ID)
	if err != nil {
		t.Fatalf("unexpected error getting balance: %v", err)
	}
	if bal != 0 {
		t.Errorf("expected initial balance 0, got %d", bal)
	}

	// Record entry: debit receivable 5000, credit payable 5000
	req := JournalEntryRequest{
		ReferenceType: "payment",
		ReferenceID:   uuid.New(),
		Description:   "first payment",
		Lines: []JournalLineRequest{
			{AccountID: receivable.ID, Amount: 5000, Type: Debit, Currency: "USD"},
			{AccountID: payable.ID, Amount: 5000, Type: Credit, Currency: "USD"},
		},
	}
	_, err = ledger.RecordEntry(ctx, req)
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}

	// Receivable balance should be +5000 (debit increases asset)
	bal, err = ledger.GetBalance(ctx, receivable.ID)
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	if bal != 5000 {
		t.Errorf("expected receivable balance 5000, got %d", bal)
	}

	// Payable balance should be -5000 (credit increases liability, stored as negative for balance tracking)
	bal, err = ledger.GetBalance(ctx, payable.ID)
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	if bal != -5000 {
		t.Errorf("expected payable balance -5000, got %d", bal)
	}

	// Record another entry: debit receivable 3000, credit payable 3000
	req2 := JournalEntryRequest{
		ReferenceType: "payment",
		ReferenceID:   uuid.New(),
		Description:   "second payment",
		Lines: []JournalLineRequest{
			{AccountID: receivable.ID, Amount: 3000, Type: Debit, Currency: "USD"},
			{AccountID: payable.ID, Amount: 3000, Type: Credit, Currency: "USD"},
		},
	}
	_, err = ledger.RecordEntry(ctx, req2)
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}

	// Receivable balance should now be 8000
	bal, err = ledger.GetBalance(ctx, receivable.ID)
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	if bal != 8000 {
		t.Errorf("expected receivable balance 8000, got %d", bal)
	}
}

func TestMultiLineEntry(t *testing.T) {
	store := newMemoryStore()
	ledger := New(store)
	ctx := context.Background()
	merchantID := uuid.New()

	receivable, _ := ledger.CreateAccount(ctx, merchantID, "receivable", AccountTypeAsset, "USD")
	payable, _ := ledger.CreateAccount(ctx, merchantID, "payable", AccountTypeLiability, "USD")
	feeRevenue, _ := ledger.CreateAccount(ctx, merchantID, "fee_revenue", AccountTypeRevenue, "USD")

	// Multi-line entry: payment of 10000, merchant gets 9700, platform fee 300
	// Debit receivable 10000, credit payable 9700, credit fee_revenue 300
	req := JournalEntryRequest{
		ReferenceType: "payment",
		ReferenceID:   uuid.New(),
		Description:   "payment with fee",
		Lines: []JournalLineRequest{
			{AccountID: receivable.ID, Amount: 10000, Type: Debit, Currency: "USD"},
			{AccountID: payable.ID, Amount: 9700, Type: Credit, Currency: "USD"},
			{AccountID: feeRevenue.ID, Amount: 300, Type: Credit, Currency: "USD"},
		},
	}

	entry, err := ledger.RecordEntry(ctx, req)
	if err != nil {
		t.Fatalf("multi-line balanced entry should succeed, got error: %v", err)
	}
	if len(entry.Lines) != 3 {
		t.Errorf("expected 3 lines, got %d", len(entry.Lines))
	}

	// Verify balances
	bal, _ := ledger.GetBalance(ctx, receivable.ID)
	if bal != 10000 {
		t.Errorf("expected receivable balance 10000, got %d", bal)
	}

	bal, _ = ledger.GetBalance(ctx, payable.ID)
	if bal != -9700 {
		t.Errorf("expected payable balance -9700, got %d", bal)
	}

	bal, _ = ledger.GetBalance(ctx, feeRevenue.ID)
	if bal != -300 {
		t.Errorf("expected fee_revenue balance -300, got %d", bal)
	}
}

func TestAccountCreation(t *testing.T) {
	store := newMemoryStore()
	ledger := New(store)
	ctx := context.Background()
	merchantID := uuid.New()

	// Create account
	acct, err := ledger.CreateAccount(ctx, merchantID, "test_account", AccountTypeAsset, "USD")
	if err != nil {
		t.Fatalf("unexpected error creating account: %v", err)
	}
	if acct == nil {
		t.Fatal("expected account, got nil")
	}
	if acct.Name != "test_account" {
		t.Errorf("expected name 'test_account', got %q", acct.Name)
	}
	if acct.Type != AccountTypeAsset {
		t.Errorf("expected type 'asset', got %q", acct.Type)
	}
	if acct.Currency != "USD" {
		t.Errorf("expected currency 'USD', got %q", acct.Currency)
	}
	if acct.Balance != 0 {
		t.Errorf("expected initial balance 0, got %d", acct.Balance)
	}
	if acct.MerchantID != merchantID {
		t.Errorf("expected merchant ID %s, got %s", merchantID, acct.MerchantID)
	}

	// Duplicate account should fail
	_, err = ledger.CreateAccount(ctx, merchantID, "test_account", AccountTypeAsset, "USD")
	if err == nil {
		t.Error("expected error for duplicate account, got nil")
	}
}

func TestEmptyEntryRejected(t *testing.T) {
	store := newMemoryStore()
	ledger := New(store)
	ctx := context.Background()

	req := JournalEntryRequest{
		ReferenceType: "test",
		ReferenceID:   uuid.New(),
		Description:   "empty",
		Lines:         []JournalLineRequest{},
	}

	_, err := ledger.RecordEntry(ctx, req)
	if err == nil {
		t.Fatal("expected error for empty entry, got nil")
	}
	if !errors.Is(err, ErrEmptyEntry) {
		t.Errorf("expected ErrEmptyEntry, got %v", err)
	}
}

func TestZeroAmountRejected(t *testing.T) {
	store := newMemoryStore()
	ledger := New(store)
	ctx := context.Background()
	merchantID := uuid.New()

	acct, _ := ledger.CreateAccount(ctx, merchantID, "test", AccountTypeAsset, "USD")

	req := JournalEntryRequest{
		ReferenceType: "test",
		ReferenceID:   uuid.New(),
		Description:   "zero amount",
		Lines: []JournalLineRequest{
			{AccountID: acct.ID, Amount: 0, Type: Debit, Currency: "USD"},
		},
	}

	_, err := ledger.RecordEntry(ctx, req)
	if err == nil {
		t.Fatal("expected error for zero amount, got nil")
	}
	if !errors.Is(err, ErrInvalidAmount) {
		t.Errorf("expected ErrInvalidAmount, got %v", err)
	}
}

func TestInvalidLineTypeRejected(t *testing.T) {
	store := newMemoryStore()
	ledger := New(store)
	ctx := context.Background()
	merchantID := uuid.New()

	acct, _ := ledger.CreateAccount(ctx, merchantID, "test", AccountTypeAsset, "USD")

	req := JournalEntryRequest{
		ReferenceType: "test",
		ReferenceID:   uuid.New(),
		Description:   "bad type",
		Lines: []JournalLineRequest{
			{AccountID: acct.ID, Amount: 100, Type: "invalid", Currency: "USD"},
		},
	}

	_, err := ledger.RecordEntry(ctx, req)
	if err == nil {
		t.Fatal("expected error for invalid line type, got nil")
	}
	if !errors.Is(err, ErrInvalidLineType) {
		t.Errorf("expected ErrInvalidLineType, got %v", err)
	}
}

func TestNonExistentAccountRejected(t *testing.T) {
	store := newMemoryStore()
	ledger := New(store)
	ctx := context.Background()
	merchantID := uuid.New()

	acct, _ := ledger.CreateAccount(ctx, merchantID, "real", AccountTypeAsset, "USD")
	fakeID := uuid.New()

	req := JournalEntryRequest{
		ReferenceType: "test",
		ReferenceID:   uuid.New(),
		Description:   "non-existent account",
		Lines: []JournalLineRequest{
			{AccountID: acct.ID, Amount: 1000, Type: Debit, Currency: "USD"},
			{AccountID: fakeID, Amount: 1000, Type: Credit, Currency: "USD"},
		},
	}

	_, err := ledger.RecordEntry(ctx, req)
	if err == nil {
		t.Fatal("expected error for non-existent account, got nil")
	}
	if !errors.Is(err, ErrAccountNotFound) {
		t.Errorf("expected ErrAccountNotFound, got %v", err)
	}
}

func TestGetBalanceNonExistentAccount(t *testing.T) {
	store := newMemoryStore()
	ledger := New(store)
	ctx := context.Background()

	_, err := ledger.GetBalance(ctx, uuid.New())
	if err == nil {
		t.Fatal("expected error for non-existent account, got nil")
	}
	if !errors.Is(err, ErrAccountNotFound) {
		t.Errorf("expected ErrAccountNotFound, got %v", err)
	}
}
