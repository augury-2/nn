# Part XIX: Ledger Architecture

## 1. Overview

The PAYOS ledger implements a double-entry accounting system that ensures every financial event is recorded as a balanced set of debits and credits. No balance can change without a corresponding, auditable journal entry. This provides complete traceability from any balance to the originating business event.

### Design Principles

1. **Double-Entry:** Every transaction creates equal debits and credits. The system is always balanced.
2. **Immutability:** Journal entries are never modified or deleted. Corrections are made through reversing entries.
3. **Traceability:** Every balance change links to a journal entry, which links to a source event (payment, refund, settlement, fee).
4. **Real-Time:** Balances are updated synchronously with journal entry creation, not through batch processes.
5. **Currency Integrity:** Accounts are currency-specific. Cross-currency operations create separate entries in each currency.
6. **Precision:** All amounts are integers in the smallest currency unit. No floating-point arithmetic.

---

## 2. Account Structure

### 2.1 Account Types (Chart of Accounts)

```
ASSETS (Debit-Normal)
├── 1000 - Provider Receivables
│   ├── 1001 - Razorpay Receivable
│   ├── 1002 - Cashfree Receivable
│   ├── 1003 - PayU Receivable
│   └── 1099 - Other Provider Receivables
├── 1100 - Bank Accounts
│   ├── 1101 - Primary Operating Account
│   ├── 1102 - Settlement Float Account
│   └── 1103 - Reserve Account
├── 1200 - Merchant Prepaid Balances
│   └── 12XX - Per-merchant prepaid accounts
└── 1300 - Accounts Receivable (Platform Fees)
    └── 13XX - Per-merchant AR

LIABILITIES (Credit-Normal)
├── 2000 - Merchant Balances Payable
│   └── 20XX - Per-merchant balance accounts
├── 2100 - Refunds Payable
│   └── 21XX - Per-merchant pending refunds
├── 2200 - Disputes Reserve
│   └── 22XX - Per-merchant dispute reserves
├── 2300 - Tax Payable
│   ├── 2301 - GST Payable
│   └── 2302 - TDS Payable
└── 2400 - Settlement Payable
    └── 24XX - Per-merchant pending settlements

REVENUE (Credit-Normal)
├── 3000 - Platform Fees Revenue
│   ├── 3001 - Transaction Fees
│   ├── 3002 - Subscription Fees
│   ├── 3003 - Recovery Fees
│   └── 3004 - Premium Feature Fees
├── 3100 - Processing Spread
│   └── 3101 - Provider Fee Markup
└── 3200 - Interest Income
    └── 3201 - Float Interest

EXPENSES (Debit-Normal)
├── 4000 - Provider Processing Fees
│   ├── 4001 - Razorpay Fees
│   ├── 4002 - Cashfree Fees
│   └── 4003 - PayU Fees
├── 4100 - Chargeback Losses
├── 4200 - Fraud Losses
└── 4300 - Operational Expenses

EQUITY (Credit-Normal)
├── 5000 - Retained Earnings
└── 5100 - Opening Balances
```

### 2.2 Account Categories

| Category | Account Type | Purpose |
|----------|-------------|---------|
| merchant_balance | Liability | Funds owed to merchant (collected minus settled) |
| provider_receivable | Asset | Funds due from provider (captured minus received) |
| platform_revenue | Revenue | Platform fee income |
| provider_fees | Expense | Cost of provider processing |
| taxes | Liability | Collected taxes pending remittance |
| suspense | Liability | Unidentified or disputed amounts |
| float | Asset | Funds in transit |
| reserve | Liability | Held for disputes/chargebacks |

### 2.3 Account Creation Rules

```go
// Accounts are created automatically during merchant onboarding
func createMerchantAccounts(merchantID UUID, currency string) error {
    accounts := []LedgerAccount{
        {
            MerchantID: merchantID,
            Code:       fmt.Sprintf("2000-%s", merchantID[:8]),
            Name:       "Merchant Balance Payable",
            Type:       "liability",
            Category:   "merchant_balance",
            Currency:   currency,
        },
        {
            MerchantID: merchantID,
            Code:       fmt.Sprintf("2100-%s", merchantID[:8]),
            Name:       "Refunds Payable",
            Type:       "liability",
            Category:   "refunds_payable",
            Currency:   currency,
        },
        {
            MerchantID: merchantID,
            Code:       fmt.Sprintf("2200-%s", merchantID[:8]),
            Name:       "Dispute Reserve",
            Type:       "liability",
            Category:   "dispute_reserve",
            Currency:   currency,
        },
        {
            MerchantID: merchantID,
            Code:       fmt.Sprintf("1300-%s", merchantID[:8]),
            Name:       "Fees Receivable",
            Type:       "asset",
            Category:   "fees_receivable",
            Currency:   currency,
        },
    }
    
    for _, acct := range accounts {
        if err := db.Create(&acct); err != nil {
            return err
        }
    }
    return nil
}
```

---

## 3. Journal Entry Design

### 3.1 Entry Structure

Every financial event creates a journal entry with the following structure:

```
JournalEntry
├── id: UUID (unique identifier)
├── entry_number: BIGINT (sequential, gap-free for audit)
├── type: ENUM (payment_capture, refund, fee, settlement, adjustment, correction)
├── description: TEXT (human-readable)
├── reference_type: VARCHAR (payment, refund, settlement, etc.)
├── reference_id: UUID (source entity)
├── currency: VARCHAR(3) (entry currency)
├── total_amount: BIGINT (sum of all debit/credit lines)
├── status: ENUM (posted, reversed)
├── effective_date: DATE (business date)
├── posted_at: TIMESTAMPTZ (posting timestamp)
├── created_by: VARCHAR (system identifier or user)
│
└── JournalLines[] (minimum 2)
    ├── ledger_account_id: UUID (target account)
    ├── type: ENUM (debit, credit)
    ├── amount: BIGINT (positive value)
    ├── currency: VARCHAR(3)
    └── description: TEXT (line-level description)
```

### 3.2 Balance Equation

At all times, the following must hold true:

```
Total Assets = Total Liabilities + Total Equity + Total Revenue - Total Expenses
```

Or equivalently:

```
Sum of all Debits = Sum of all Credits (across all journal lines ever posted)
```

### 3.3 Database Constraints

```sql
-- Ensure every journal entry balances
CREATE OR REPLACE FUNCTION check_journal_balance()
RETURNS TRIGGER AS $$
DECLARE
    total_debits BIGINT;
    total_credits BIGINT;
BEGIN
    SELECT 
        COALESCE(SUM(CASE WHEN type = 'debit' THEN amount ELSE 0 END), 0),
        COALESCE(SUM(CASE WHEN type = 'credit' THEN amount ELSE 0 END), 0)
    INTO total_debits, total_credits
    FROM journal_lines
    WHERE journal_entry_id = NEW.id;
    
    IF total_debits != total_credits THEN
        RAISE EXCEPTION 'Journal entry % is unbalanced: debits=% credits=%',
            NEW.id, total_debits, total_credits;
    END IF;
    
    IF total_debits = 0 THEN
        RAISE EXCEPTION 'Journal entry % has no lines', NEW.id;
    END IF;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Trigger fires after all lines are inserted (deferred constraint)
CREATE CONSTRAINT TRIGGER trg_check_journal_balance
    AFTER INSERT ON journal_entries
    DEFERRABLE INITIALLY DEFERRED
    FOR EACH ROW
    EXECUTE FUNCTION check_journal_balance();
```

---

## 4. Transaction Flows

### 4.1 Payment Capture

When a payment is successfully captured:

```
Event: Payment of INR 1,000 captured via Razorpay
Provider Fee: INR 20 (2%)
Platform Fee: INR 5 (0.5%)

Journal Entry:
┌─────────────────────────────────┬────────┬─────────┐
│ Account                         │ Debit  │ Credit  │
├─────────────────────────────────┼────────┼─────────┤
│ Provider Receivable (Razorpay)  │ 1,000  │         │
│ Merchant Balance Payable        │        │   975   │
│ Platform Fee Revenue            │        │    5    │
│ Provider Fee Expense            │   20   │         │
│ Provider Fee Payable            │        │   20    │
│ GST Payable (on platform fee)   │        │    0.9  │ (18% GST on INR 5)
│ Platform Fee Revenue (net)      │    0.9 │         │ (adjust for GST)
└─────────────────────────────────┴────────┴─────────┘

Simplified (if provider fee is netted):
┌─────────────────────────────────┬────────┬─────────┐
│ Account                         │ Debit  │ Credit  │
├─────────────────────────────────┼────────┼─────────┤
│ Provider Receivable (Razorpay)  │  980   │         │ (net of provider fee)
│ Provider Fee Expense            │   20   │         │
│ Merchant Balance Payable        │        │   975   │
│ Platform Fee Revenue            │        │    5    │
│ GST Payable                     │        │   0.9   │
│ Net Revenue Adjustment          │  0.9   │         │
└─────────────────────────────────┴────────┴─────────┘
Total Debits = Total Credits = 1,000.9
```

### 4.2 Refund Processing

When a refund of INR 500 is processed:

```
Event: Partial refund of INR 500 on INR 1,000 payment

Journal Entry:
┌─────────────────────────────────┬────────┬─────────┐
│ Account                         │ Debit  │ Credit  │
├─────────────────────────────────┼────────┼─────────┤
│ Merchant Balance Payable        │  500   │         │ (reduce merchant balance)
│ Provider Receivable (Razorpay)  │        │   500   │ (provider will deduct)
│ Platform Fee Revenue            │  2.5   │         │ (reverse proportional fee)
│ Refund Fee Receivable           │        │   2.5   │ (or per merchant agreement)
└─────────────────────────────────┴────────┴─────────┘
Total Debits = Total Credits = 502.5
```

### 4.3 Settlement Received

When provider settles funds to PAYOS bank account:

```
Event: Razorpay settles INR 50,000 (covering multiple payments)

Journal Entry:
┌─────────────────────────────────┬────────┬─────────┐
│ Account                         │ Debit  │ Credit  │
├─────────────────────────────────┼────────┼─────────┤
│ Bank Account (Operating)        │ 50,000 │         │
│ Provider Receivable (Razorpay)  │        │  50,000 │
└─────────────────────────────────┴────────┴─────────┘
Total Debits = Total Credits = 50,000
```

### 4.4 Merchant Payout

When PAYOS pays out to merchant:

```
Event: Pay INR 48,000 to Merchant XYZ

Journal Entry:
┌─────────────────────────────────┬────────┬─────────┐
│ Account                         │ Debit  │ Credit  │
├─────────────────────────────────┼────────┼─────────┤
│ Merchant Balance Payable        │ 48,000 │         │ (reduce liability)
│ Bank Account (Operating)        │        │  48,000 │ (reduce bank balance)
└─────────────────────────────────┴────────┴─────────┘
Total Debits = Total Credits = 48,000
```

### 4.5 Dispute / Chargeback

When a dispute is received:

```
Event: Chargeback of INR 1,000 received

Journal Entry (Reserve Creation):
┌─────────────────────────────────┬────────┬─────────┐
│ Account                         │ Debit  │ Credit  │
├─────────────────────────────────┼────────┼─────────┤
│ Merchant Balance Payable        │  1,000 │         │ (hold from merchant)
│ Dispute Reserve                 │        │   1,000 │ (reserve for dispute)
└─────────────────────────────────┴────────┴─────────┘

If dispute is lost:
┌─────────────────────────────────┬────────┬─────────┐
│ Account                         │ Debit  │ Credit  │
├─────────────────────────────────┼────────┼─────────┤
│ Dispute Reserve                 │  1,000 │         │ (release reserve)
│ Provider Receivable             │        │   1,000 │ (provider deducts)
│ Chargeback Loss Expense         │  1,000 │         │ (or merchant bears)
│ Merchant Chargeback Payable     │        │   1,000 │ (merchant owes)
└─────────────────────────────────┴────────┴─────────┘

If dispute is won:
┌─────────────────────────────────┬────────┬─────────┐
│ Account                         │ Debit  │ Credit  │
├─────────────────────────────────┼────────┼─────────┤
│ Dispute Reserve                 │  1,000 │         │ (release reserve)
│ Merchant Balance Payable        │        │   1,000 │ (restore to merchant)
└─────────────────────────────────┴────────┴─────────┘
```

### 4.6 Platform Fee Collection

Monthly platform fee invoice:

```
Event: Collect INR 10,000 monthly subscription from Merchant XYZ

Journal Entry:
┌─────────────────────────────────┬────────┬─────────┐
│ Account                         │ Debit  │ Credit  │
├─────────────────────────────────┼────────┼─────────┤
│ Fees Receivable (Merchant XYZ)  │ 10,000 │         │
│ Subscription Revenue            │        │   8,474 │ (net of GST)
│ GST Payable                     │        │   1,526 │ (18% GST)
└─────────────────────────────────┴────────┴─────────┘
```

---

## 5. Balance Computation

### 5.1 Balance Update Strategy

Balances are maintained in real-time using atomic database operations:

```go
func postJournalEntry(tx *sql.Tx, entry *JournalEntry, lines []JournalLine) error {
    // 1. Insert journal entry
    if err := tx.InsertJournalEntry(entry); err != nil {
        return err
    }
    
    // 2. Insert all lines
    for _, line := range lines {
        if err := tx.InsertJournalLine(&line); err != nil {
            return err
        }
    }
    
    // 3. Update account balances atomically
    for _, line := range lines {
        var balanceChange int64
        if line.Type == "debit" {
            // Debits increase asset/expense accounts, decrease liability/revenue/equity
            balanceChange = line.Amount
        } else {
            // Credits increase liability/revenue/equity, decrease asset/expense
            balanceChange = -line.Amount
        }
        
        // For liability/revenue/equity accounts, flip the sign
        // (credit-normal accounts: credit increases balance)
        account := getAccount(line.LedgerAccountID)
        if account.IsCredit Normal() {
            balanceChange = -balanceChange
        }
        
        result := tx.Exec(`
            UPDATE ledger_accounts 
            SET balance = balance + $1, updated_at = NOW()
            WHERE id = $2
        `, balanceChange, line.LedgerAccountID)
        
        if result.RowsAffected() != 1 {
            return ErrAccountNotFound
        }
    }
    
    // 4. Verify balance constraints
    for _, line := range lines {
        account := getAccount(line.LedgerAccountID)
        if account.Balance < 0 && !account.AllowNegative {
            return ErrInsufficientBalance
        }
    }
    
    return nil
}
```

### 5.2 Balance Verification

Periodic reconciliation verifies computed balances match journal line sums:

```sql
-- Verification query: computed balance vs. sum of journal lines
SELECT 
    la.id,
    la.code,
    la.name,
    la.balance AS stored_balance,
    COALESCE(SUM(CASE WHEN jl.type = 'debit' THEN jl.amount ELSE 0 END), 0) -
    COALESCE(SUM(CASE WHEN jl.type = 'credit' THEN jl.amount ELSE 0 END), 0) AS computed_balance_debit_normal,
    CASE 
        WHEN la.type IN ('liability', 'revenue', 'equity') THEN
            COALESCE(SUM(CASE WHEN jl.type = 'credit' THEN jl.amount ELSE 0 END), 0) -
            COALESCE(SUM(CASE WHEN jl.type = 'debit' THEN jl.amount ELSE 0 END), 0)
        ELSE
            COALESCE(SUM(CASE WHEN jl.type = 'debit' THEN jl.amount ELSE 0 END), 0) -
            COALESCE(SUM(CASE WHEN jl.type = 'credit' THEN jl.amount ELSE 0 END), 0)
    END AS computed_balance
FROM ledger_accounts la
LEFT JOIN journal_lines jl ON jl.ledger_account_id = la.id
LEFT JOIN journal_entries je ON je.id = jl.journal_entry_id AND je.status = 'posted'
GROUP BY la.id, la.code, la.name, la.balance, la.type
HAVING la.balance != CASE 
    WHEN la.type IN ('liability', 'revenue', 'equity') THEN
        COALESCE(SUM(CASE WHEN jl.type = 'credit' THEN jl.amount ELSE 0 END), 0) -
        COALESCE(SUM(CASE WHEN jl.type = 'debit' THEN jl.amount ELSE 0 END), 0)
    ELSE
        COALESCE(SUM(CASE WHEN jl.type = 'debit' THEN jl.amount ELSE 0 END), 0) -
        COALESCE(SUM(CASE WHEN jl.type = 'credit' THEN jl.amount ELSE 0 END), 0)
    END;
```

If any discrepancy is found, it triggers an immediate alert and investigation.

---

## 6. Audit Trail

### 6.1 Complete Traceability Chain

Every balance can be traced through this chain:

```
Current Balance
    └── Journal Lines (all debits and credits for this account)
        └── Journal Entry (balanced transaction)
            └── Reference (payment, refund, settlement, etc.)
                └── Source Event (Kafka event that triggered the entry)
                    └── Provider Transaction (external system interaction)
```

### 6.2 Audit Query Examples

```sql
-- Trace all movements for a merchant's balance account in January 2024
SELECT 
    je.entry_number,
    je.type,
    je.description,
    je.reference_type,
    je.reference_id,
    jl.type AS line_type,
    jl.amount,
    je.posted_at
FROM journal_lines jl
JOIN journal_entries je ON je.id = jl.journal_entry_id
WHERE jl.ledger_account_id = $1  -- merchant balance account
AND je.posted_at >= '2024-01-01'
AND je.posted_at < '2024-02-01'
AND je.status = 'posted'
ORDER BY je.entry_number;

-- Reconstruct balance at any point in time
SELECT 
    CASE 
        WHEN la.type IN ('liability', 'revenue', 'equity') THEN
            COALESCE(SUM(CASE WHEN jl.type = 'credit' THEN jl.amount ELSE -jl.amount END), 0)
        ELSE
            COALESCE(SUM(CASE WHEN jl.type = 'debit' THEN jl.amount ELSE -jl.amount END), 0)
    END AS balance_at_time
FROM ledger_accounts la
LEFT JOIN journal_lines jl ON jl.ledger_account_id = la.id
LEFT JOIN journal_entries je ON je.id = jl.journal_entry_id
WHERE la.id = $1
AND je.posted_at <= $2  -- point in time
AND je.status = 'posted';
```

### 6.3 Immutability Enforcement

```sql
-- Prevent any UPDATE or DELETE on journal_entries
CREATE OR REPLACE FUNCTION prevent_journal_modification()
RETURNS TRIGGER AS $$
BEGIN
    IF TG_OP = 'DELETE' THEN
        RAISE EXCEPTION 'Cannot delete journal entries. Use reversing entries instead.';
    END IF;
    
    IF TG_OP = 'UPDATE' THEN
        -- Only allow status change to 'reversed' and setting reversed_by
        IF NEW.status = 'reversed' AND OLD.status = 'posted' THEN
            RETURN NEW;
        END IF;
        RAISE EXCEPTION 'Cannot modify journal entries. Create a reversing entry instead.';
    END IF;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_immutable_journal_entries
    BEFORE UPDATE OR DELETE ON journal_entries
    FOR EACH ROW
    EXECUTE FUNCTION prevent_journal_modification();

-- Prevent any modification of journal lines
CREATE TRIGGER trg_immutable_journal_lines
    BEFORE UPDATE OR DELETE ON journal_lines
    FOR EACH ROW
    EXECUTE FUNCTION prevent_modification('journal_lines');
```

---

## 7. Correction Procedures

### 7.1 Reversing Entry

When a journal entry needs correction (e.g., posted with wrong amount):

```go
func reverseJournalEntry(originalEntryID UUID, reason string) (*JournalEntry, error) {
    original, err := db.GetJournalEntry(originalEntryID)
    if err != nil {
        return nil, err
    }
    
    if original.Status == "reversed" {
        return nil, ErrAlreadyReversed
    }
    
    originalLines, err := db.GetJournalLines(originalEntryID)
    if err != nil {
        return nil, err
    }
    
    // Create reversing entry (flip debits and credits)
    reversingEntry := &JournalEntry{
        Type:          "correction",
        Description:   fmt.Sprintf("Reversal of entry %d: %s", original.EntryNumber, reason),
        ReferenceType: original.ReferenceType,
        ReferenceID:   original.ReferenceID,
        Currency:      original.Currency,
        TotalAmount:   original.TotalAmount,
        Status:        "posted",
        PostedAt:      time.Now(),
        EffectiveDate: time.Now().Format("2006-01-02"),
        CreatedBy:     "system:reversal",
    }
    
    var reversingLines []JournalLine
    for _, line := range originalLines {
        reversingLines = append(reversingLines, JournalLine{
            LedgerAccountID: line.LedgerAccountID,
            Type:            flipType(line.Type), // debit -> credit, credit -> debit
            Amount:          line.Amount,
            Currency:        line.Currency,
            Description:     fmt.Sprintf("Reversal: %s", line.Description),
        })
    }
    
    tx := db.Begin()
    
    // Post reversing entry
    if err := postJournalEntry(tx, reversingEntry, reversingLines); err != nil {
        tx.Rollback()
        return nil, err
    }
    
    // Mark original as reversed
    tx.Exec("UPDATE journal_entries SET status = 'reversed', reversed_by = $1 WHERE id = $2",
        reversingEntry.ID, originalEntryID)
    
    tx.Commit()
    return reversingEntry, nil
}
```

### 7.2 Correction Entry

After reversing the incorrect entry, post the correct entry:

```go
func correctJournalEntry(originalEntryID UUID, correctedLines []JournalLine, reason string) error {
    // Step 1: Reverse the original
    _, err := reverseJournalEntry(originalEntryID, reason)
    if err != nil {
        return err
    }
    
    // Step 2: Post the correct entry
    correctedEntry := &JournalEntry{
        Type:        "correction",
        Description: fmt.Sprintf("Correction for entry %s: %s", originalEntryID, reason),
        // ... fill from context
    }
    
    return postJournalEntry(db, correctedEntry, correctedLines)
}
```

---

## 8. Reporting

### 8.1 Trial Balance

```sql
SELECT 
    la.type AS account_type,
    la.category,
    la.code,
    la.name,
    la.currency,
    la.balance,
    CASE 
        WHEN la.type IN ('asset', 'expense') AND la.balance > 0 THEN la.balance
        WHEN la.type IN ('liability', 'revenue', 'equity') AND la.balance < 0 THEN ABS(la.balance)
        ELSE 0
    END AS debit_balance,
    CASE 
        WHEN la.type IN ('liability', 'revenue', 'equity') AND la.balance > 0 THEN la.balance
        WHEN la.type IN ('asset', 'expense') AND la.balance < 0 THEN ABS(la.balance)
        ELSE 0
    END AS credit_balance
FROM ledger_accounts la
WHERE la.status = 'active'
ORDER BY la.code;

-- Verification: total debit balances = total credit balances
```

### 8.2 Merchant Statement

```sql
-- Generate merchant statement for a period
SELECT 
    je.posted_at,
    je.entry_number,
    je.type,
    je.description,
    je.reference_type,
    je.reference_id,
    CASE WHEN jl.type = 'debit' THEN jl.amount ELSE 0 END AS debits,
    CASE WHEN jl.type = 'credit' THEN jl.amount ELSE 0 END AS credits,
    SUM(CASE WHEN jl.type = 'credit' THEN jl.amount ELSE -jl.amount END) 
        OVER (ORDER BY je.entry_number) AS running_balance
FROM journal_lines jl
JOIN journal_entries je ON je.id = jl.journal_entry_id
WHERE jl.ledger_account_id = $1  -- merchant balance account
AND je.posted_at BETWEEN $2 AND $3
AND je.status = 'posted'
ORDER BY je.entry_number;
```

### 8.3 Revenue Report

```sql
-- Platform revenue summary by type for a period
SELECT 
    je.type,
    COUNT(*) AS entry_count,
    SUM(jl.amount) AS total_amount,
    la.currency
FROM journal_lines jl
JOIN journal_entries je ON je.id = jl.journal_entry_id
JOIN ledger_accounts la ON la.id = jl.ledger_account_id
WHERE la.type = 'revenue'
AND jl.type = 'credit'
AND je.posted_at BETWEEN $1 AND $2
AND je.status = 'posted'
GROUP BY je.type, la.currency
ORDER BY total_amount DESC;
```

---

## 9. Concurrency and Performance

### 9.1 Account-Level Serialization

To prevent lost updates on account balances:

```go
// Option 1: Row-level lock on account during entry posting
tx.Exec("SELECT id FROM ledger_accounts WHERE id = ANY($1) FOR UPDATE", accountIDs)

// Option 2: Advisory locks for high-contention accounts
tx.Exec("SELECT pg_advisory_xact_lock($1)", accountID.Int64())
```

### 9.2 High-Throughput Accounts

For accounts with very high write frequency (e.g., platform revenue account):

```go
// Batch journal entries into periodic summaries
// Instead of one entry per transaction, batch into 1-minute windows

type BatchAccumulator struct {
    entries    []*PendingEntry
    mu         sync.Mutex
    flushEvery time.Duration
}

func (ba *BatchAccumulator) Add(entry *PendingEntry) {
    ba.mu.Lock()
    ba.entries = append(ba.entries, entry)
    ba.mu.Unlock()
}

func (ba *BatchAccumulator) Flush() error {
    ba.mu.Lock()
    entries := ba.entries
    ba.entries = nil
    ba.mu.Unlock()
    
    if len(entries) == 0 {
        return nil
    }
    
    // Create one journal entry with sum of all individual entries
    // Individual entries are still recorded in event store for full audit
    return postBatchedEntry(entries)
}
```

### 9.3 Read Performance

For balance queries (dashboard, API):
- Current balance: Direct read from ledger_accounts.balance (O(1))
- Historical balance: Materialized views refreshed periodically
- Statement generation: Read replica with appropriate indexes

---

## 10. Financial Controls

### 10.1 Segregation of Duties

- Journal entries created by system processes (automated, event-driven)
- Manual entries require dual approval (maker-checker)
- Reversals require senior approval (finance team lead)
- Balance corrections require CFO approval

### 10.2 Automated Controls

```go
// Control: No single entry can exceed threshold without approval
func validateEntryThreshold(entry *JournalEntry) error {
    if entry.TotalAmount > thresholdForManualApproval {
        return ErrRequiresApproval
    }
    return nil
}

// Control: Daily movement limits per account
func validateDailyLimit(accountID UUID, newAmount int64) error {
    todayTotal := db.QueryRow(`
        SELECT COALESCE(SUM(jl.amount), 0)
        FROM journal_lines jl
        JOIN journal_entries je ON je.id = jl.journal_entry_id
        WHERE jl.ledger_account_id = $1
        AND je.posted_at >= CURRENT_DATE
        AND je.status = 'posted'
    `, accountID)
    
    if todayTotal + newAmount > dailyLimit {
        return ErrDailyLimitExceeded
    }
    return nil
}

// Control: Negative balance prevention (except for approved accounts)
func validateNonNegative(accountID UUID, projectedBalance int64) error {
    account := getAccount(accountID)
    if !account.AllowNegative && projectedBalance < 0 {
        return ErrInsufficientBalance
    }
    return nil
}
```

### 10.3 Reconciliation Triggers

The ledger service automatically triggers reconciliation when:
- Provider settlement is received (match against provider receivable)
- Merchant payout is processed (match against bank statement)
- Daily close (verify all accounts balance)
- Any manual entry is posted (immediate verification)
