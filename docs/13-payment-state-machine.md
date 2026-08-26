# Part XVII: Payment State Machine

## 1. Overview

The PAYOS payment state machine defines all legal states and transitions for payment processing. It is the single authoritative source for what operations are permitted on a payment at any point in its lifecycle. The state machine enforces correctness, prevents double-processing, and ensures auditability.

### Design Principles

1. **Explicit Transitions:** Every state transition is explicitly defined. Undefined transitions are illegal and rejected.
2. **Idempotent Transitions:** Attempting a transition that has already occurred returns the current state without side effects.
3. **Atomic State Changes:** State transitions are atomic database operations. A payment is never in an intermediate state.
4. **Audit Trail:** Every transition records: old state, new state, actor, timestamp, reason, and trigger event.
5. **No Backward Transitions:** States only move forward (with the exception of recovery from requires_action back to processing for retry scenarios).
6. **Terminal States:** succeeded, failed, and canceled are terminal. No further transitions are possible.

---

## 2. PaymentIntent State Machine

### 2.1 States

| State | Description | Terminal | Mutable Fields |
|-------|-------------|----------|----------------|
| `created` | Intent created, awaiting payment method or confirmation | No | amount, currency, metadata, payment_method_types |
| `processing` | Payment attempt in progress | No | None |
| `requires_action` | Customer action required (3DS, redirect, OTP) | No | None |
| `succeeded` | Payment completed successfully | Yes | None |
| `failed` | All attempts exhausted, payment failed | Yes | None |
| `canceled` | Intent canceled by merchant or system | Yes | None |

### 2.2 State Transition Diagram

```
                    ┌─────────────┐
                    │   CREATED   │
                    └──────┬──────┘
                           │
              ┌────────────┼────────────────┐
              │            │                │
              ▼            ▼                ▼
     ┌────────────┐  ┌──────────┐   ┌───────────┐
     │ PROCESSING │  │ CANCELED │   │  EXPIRED  │
     └─────┬──────┘  └──────────┘   │(→CANCELED)│
           │                         └───────────┘
     ┌─────┼──────────────┐
     │     │              │
     ▼     ▼              ▼
┌─────────┐ ┌───────────────┐ ┌────────┐
│SUCCEEDED│ │REQUIRES_ACTION│ │ FAILED │
└─────────┘ └───────┬───────┘ └────────┘
                     │              ▲
                     │              │
                     ▼              │
               ┌──────────┐        │
               │PROCESSING│────────┘
               │ (retry)  │
               └─────┬────┘
                     │
                     ▼
               ┌──────────┐
               │SUCCEEDED │
               └──────────┘
```

### 2.3 Legal Transitions

| From | To | Trigger | Conditions | Side Effects |
|------|----|---------|------------|--------------|
| created | processing | confirm_payment | Valid payment method provided | Creates PaymentAttempt, triggers routing |
| created | canceled | cancel_intent | No payment in progress | Emits intent.canceled event |
| created | canceled | system_expire | expires_at reached | Emits intent.expired event |
| processing | succeeded | payment_captured | Provider confirms capture | Creates Payment record, emits event |
| processing | requires_action | action_required | Provider requires customer action (3DS) | Stores action details |
| processing | failed | attempt_failed | Max attempts reached OR non-retryable failure | Emits intent.failed event |
| processing | processing | retry_attempt | Previous attempt failed, retryable, attempts remaining | Creates new PaymentAttempt, re-routes |
| requires_action | processing | action_completed | Customer completed action (3DS success) | Resumes provider flow |
| requires_action | failed | action_failed | Customer failed action (3DS failed) | Marks attempt failed |
| requires_action | canceled | action_timeout | Action not completed within timeout | Emits intent.canceled event |

### 2.4 Illegal Transitions (Explicitly Prevented)

| From | To | Reason |
|------|-----|--------|
| succeeded | ANY | Terminal state, payment is complete |
| failed | ANY | Terminal state, all attempts exhausted |
| canceled | ANY | Terminal state, intent was canceled |
| processing | created | No backward transitions |
| requires_action | created | No backward transitions |
| created | succeeded | Must go through processing |
| created | failed | Must have at least one attempt |
| created | requires_action | Must go through processing first |

---

## 3. PaymentAttempt State Machine

### 3.1 States

| State | Description | Terminal |
|-------|-------------|----------|
| `processing` | Attempt sent to provider, awaiting response | No |
| `authorized` | Provider authorized the payment (for manual capture) | No |
| `captured` | Payment captured (money collected) | Yes |
| `failed` | Attempt failed | Yes |
| `canceled` | Attempt canceled (e.g., authorization voided) | Yes |

### 3.2 State Transition Diagram

```
              ┌────────────┐
              │ PROCESSING │
              └─────┬──────┘
                    │
        ┌───────────┼───────────┐
        │           │           │
        ▼           ▼           ▼
  ┌──────────┐ ┌──────────┐ ┌────────┐
  │AUTHORIZED│ │ CAPTURED │ │ FAILED │
  └────┬─────┘ └──────────┘ └────────┘
       │
       ├────────────┐
       │            │
       ▼            ▼
  ┌──────────┐ ┌──────────┐
  │ CAPTURED │ │ CANCELED │
  └──────────┘ │  (void)  │
               └──────────┘
```

### 3.3 Legal Transitions

| From | To | Trigger | Conditions |
|------|----|---------|------------|
| processing | authorized | provider_authorized | capture_method = manual AND provider confirms auth |
| processing | captured | provider_captured | capture_method = automatic AND provider confirms |
| processing | failed | provider_declined | Provider returns decline/error |
| processing | failed | timeout | Provider call timed out (after all retries) |
| authorized | captured | capture_payment | Merchant requests capture within auth window |
| authorized | canceled | void_authorization | Merchant cancels before capture |
| authorized | canceled | auth_expired | Authorization window expired (typically 5-7 days) |

---

## 4. Payment State Machine (Post-Capture)

### 4.1 States

| State | Description | Terminal |
|-------|-------------|----------|
| `captured` | Payment captured, money collected | No |
| `partially_refunded` | Some amount refunded | No |
| `refunded` | Full amount refunded | Yes |
| `disputed` | Chargeback/dispute in progress | No |

### 4.2 State Transition Diagram

```
  ┌──────────┐
  │ CAPTURED │
  └────┬─────┘
       │
       ├──────────────────┐
       │                  │
       ▼                  ▼
┌──────────────────┐ ┌──────────┐
│PARTIALLY_REFUNDED│ │ DISPUTED │
└────────┬─────────┘ └────┬─────┘
         │                 │
         ├─────┐     ┌────┼────┐
         │     │     │    │    │
         ▼     ▼     ▼    ▼    ▼
   ┌──────────┐│  ┌────┐┌────┐┌────────┐
   │ REFUNDED ││  │WON ││LOST││ACCEPTED│
   └──────────┘│  └────┘└────┘└────────┘
               │
               ▼
         ┌──────────┐
         │ DISPUTED │
         └──────────┘
```

### 4.3 Legal Transitions

| From | To | Trigger | Conditions |
|------|----|---------|------------|
| captured | partially_refunded | refund_succeeded | Refund amount < payment amount |
| captured | refunded | refund_succeeded | Refund amount = payment amount |
| captured | disputed | dispute_opened | Provider notifies of chargeback |
| partially_refunded | refunded | refund_succeeded | Total refunds = payment amount |
| partially_refunded | disputed | dispute_opened | Dispute on remaining amount |

---

## 5. Refund State Machine

### 5.1 States and Transitions

```
  ┌─────────┐
  │ PENDING │ (awaiting approval if required)
  └────┬────┘
       │
       ▼
  ┌────────────┐
  │ PROCESSING │ (sent to provider)
  └─────┬──────┘
        │
   ┌────┼────┐
   │         │
   ▼         ▼
┌──────────┐ ┌────────┐
│SUCCEEDED │ │ FAILED │
└──────────┘ └────────┘
```

| From | To | Trigger | Conditions |
|------|----|---------|------------|
| pending | processing | approved / auto_approved | Approval received or not required |
| pending | canceled | canceled | Merchant cancels before processing |
| processing | succeeded | provider_confirmed | Provider confirms refund |
| processing | failed | provider_declined | Provider rejects refund |

---

## 6. Dispute State Machine

### 6.1 States and Transitions

```
  ┌────────────────┐
  │ NEEDS_RESPONSE │
  └───────┬────────┘
          │
     ┌────┼────────────┐
     │    │            │
     ▼    ▼            ▼
┌────────────┐  ┌──────────┐
│UNDER_REVIEW│  │ ACCEPTED │
└─────┬──────┘  └──────────┘
      │
   ┌──┼──┐
   │     │
   ▼     ▼
┌─────┐ ┌──────┐
│ WON │ │ LOST │
└─────┘ └──────┘
```

| From | To | Trigger | Conditions |
|------|----|---------|------------|
| needs_response | under_review | evidence_submitted | Merchant submits evidence before deadline |
| needs_response | accepted | merchant_accepted | Merchant accepts the dispute |
| needs_response | lost | deadline_passed | Evidence deadline passed without response |
| under_review | won | provider_resolved | Provider rules in merchant's favor |
| under_review | lost | provider_resolved | Provider rules in customer's favor |

---

## 7. Prevention of Double-Processing

### 7.1 Double Capture Prevention

**Scenario:** Two capture requests for the same authorized payment arrive simultaneously.

**Prevention Mechanism:**

```go
// Acquire distributed lock on payment attempt
lockKey := fmt.Sprintf("capture:%s", attemptID)
lock, err := redis.AcquireLock(ctx, lockKey, 30*time.Second)
if err != nil {
    return ErrCaptureLockFailed
}
defer lock.Release()

// Check current state within transaction
tx := db.BeginSerializable()
attempt, err := tx.GetPaymentAttemptForUpdate(attemptID)
if attempt.Status != "authorized" {
    tx.Rollback()
    if attempt.Status == "captured" {
        return IdempotentResponse(attempt) // Already captured, return success
    }
    return ErrInvalidState
}

// Execute capture
attempt.Status = "captured"
attempt.CapturedAt = time.Now()
tx.SavePaymentAttempt(attempt)
tx.Commit()
```

**Layers of Protection:**
1. **Redis Distributed Lock:** Only one capture request can hold the lock
2. **SELECT FOR UPDATE:** Database-level row lock prevents concurrent modification
3. **State Check:** Application verifies state before transition
4. **Idempotency:** If already captured, return existing result
5. **Audit Log:** Both attempts are logged for forensic review

### 7.2 Double Refund Prevention

**Scenario:** Merchant submits two refund requests with different idempotency keys for the same payment.

**Prevention Mechanism:**

```go
// Check total refunded amount
tx := db.BeginSerializable()
payment, err := tx.GetPaymentForUpdate(paymentID)

totalRefunded := payment.RefundedAmount
pendingRefunds, err := tx.GetPendingRefunds(paymentID)
for _, r := range pendingRefunds {
    totalRefunded += r.Amount
}

if totalRefunded + requestedAmount > payment.Amount {
    tx.Rollback()
    return ErrRefundExceedsPayment
}

// Create refund
refund := &Refund{
    PaymentID: paymentID,
    Amount: requestedAmount,
    Status: "pending",
}
tx.CreateRefund(refund)
tx.Commit()
```

**Layers of Protection:**
1. **Idempotency Key:** Same key returns same result without re-processing
2. **Amount Check:** Total refunds (including pending) cannot exceed payment amount
3. **Serializable Transaction:** Prevents race condition in amount calculation
4. **Database Constraint:** Application-level check backed by periodic consistency verification

### 7.3 Duplicate Retry Prevention

**Scenario:** Routing engine receives two retry signals for the same failed attempt.

**Prevention Mechanism:**

```go
// Atomic attempt counter increment
lockKey := fmt.Sprintf("retry:%s", intentID)
lock, err := redis.AcquireLock(ctx, lockKey, 10*time.Second)
if err != nil {
    return ErrRetryLockFailed
}
defer lock.Release()

// Check attempt count
intent, err := db.GetPaymentIntentForUpdate(intentID)
currentAttempts := db.CountAttempts(intentID)

if currentAttempts >= maxAttempts {
    return ErrMaxAttemptsReached
}

// Check last attempt is in terminal state
lastAttempt := db.GetLatestAttempt(intentID)
if lastAttempt.Status == "processing" {
    return ErrAttemptInProgress
}

// Create new attempt with incremented number
newAttempt := &PaymentAttempt{
    PaymentIntentID: intentID,
    AttemptNumber: currentAttempts + 1,
    Status: "processing",
}
db.CreatePaymentAttempt(newAttempt)
```

**Layers of Protection:**
1. **Distributed Lock:** Only one retry can execute at a time per intent
2. **Attempt Counter:** Enforces maximum attempts
3. **In-Progress Check:** Cannot create new attempt while one is active
4. **Unique Constraint:** (payment_intent_id, attempt_number) prevents duplicate records

### 7.4 Duplicate Webhook Prevention

**Scenario:** Provider sends the same webhook event twice (common during provider retries).

**Prevention Mechanism:**

```go
// Unique constraint on (provider_id, provider_event_id)
webhookEvent := &WebhookEvent{
    ProviderID: providerID,
    ProviderEventID: event.ID,
    Payload: event.Payload,
    Status: "received",
}

err := db.CreateWebhookEvent(webhookEvent)
if err == ErrUniqueViolation {
    // Already received this webhook
    existing := db.GetWebhookByProviderEvent(providerID, event.ID)
    if existing.Status == "processed" {
        return HTTP200 // Acknowledge, already processed
    }
    // If still processing, check idempotency
    return HTTP200
}

// Process new webhook
processWebhook(webhookEvent)
```

**Layers of Protection:**
1. **Database Unique Constraint:** (provider_id, provider_event_id) prevents duplicate records
2. **Idempotent Processing:** If event already processed, acknowledge without re-processing
3. **Redis Deduplication:** Short-term in-memory deduplication for high-frequency duplicates
4. **Event Fingerprinting:** Hash of payload used as secondary deduplication check

### 7.5 Duplicate Settlement Prevention

**Scenario:** Settlement file imported twice, or overlapping settlement periods.

**Prevention Mechanism:**

```go
// Check for existing settlement
existing := db.GetSettlement(providerID, providerSettlementID)
if existing != nil {
    return ErrSettlementAlreadyImported
}

// Check for overlapping period
overlapping := db.GetSettlementsInPeriod(
    merchantID, providerID, periodStart, periodEnd,
)
if len(overlapping) > 0 {
    // Flag for manual review, do not auto-process
    return ErrOverlappingSettlement
}
```

**Layers of Protection:**
1. **Unique Provider Settlement ID:** Prevents same file from being imported twice
2. **Period Overlap Check:** Detects overlapping settlement periods
3. **Transaction Matching:** Settlement lines matched to existing payments - duplicate lines detected
4. **Reconciliation Verification:** Post-import verification ensures no double-counting

---

## 8. Concurrency Control

### 8.1 Optimistic Concurrency (Version Fields)

For configuration entities (routing rules, merchant settings):

```go
// Update with version check
result := db.Exec(`
    UPDATE routing_rules 
    SET conditions = $1, version = version + 1, updated_at = NOW()
    WHERE id = $2 AND version = $3
`, newConditions, ruleID, expectedVersion)

if result.RowsAffected() == 0 {
    return ErrConcurrentModification
}
```

### 8.2 Pessimistic Locking (SELECT FOR UPDATE)

For financial state transitions:

```go
// Lock the payment intent row
tx := db.Begin()
intent := tx.QueryRow(`
    SELECT * FROM payment_intents 
    WHERE id = $1 
    FOR UPDATE NOWAIT
`, intentID)
// NOWAIT causes immediate failure if row is locked
```

### 8.3 Distributed Locking (Redis)

For cross-instance coordination:

```go
// Lock with timeout and automatic renewal
lock := redis.NewLock(key, redis.LockOptions{
    TTL:        30 * time.Second,
    RetryDelay: 50 * time.Millisecond,
    MaxRetries: 3,
})

if err := lock.Acquire(ctx); err != nil {
    return ErrCouldNotAcquireLock
}
defer lock.Release(ctx)
```

---

## 9. State Machine Implementation

### 9.1 Go Implementation Pattern

```go
type PaymentIntentState string

const (
    StateCreated        PaymentIntentState = "created"
    StateProcessing     PaymentIntentState = "processing"
    StateRequiresAction PaymentIntentState = "requires_action"
    StateSucceeded      PaymentIntentState = "succeeded"
    StateFailed         PaymentIntentState = "failed"
    StateCanceled       PaymentIntentState = "canceled"
)

type Transition struct {
    From      PaymentIntentState
    To        PaymentIntentState
    Event     string
    Guard     func(intent *PaymentIntent) error
    Action    func(intent *PaymentIntent) error
}

var legalTransitions = []Transition{
    {
        From:  StateCreated,
        To:    StateProcessing,
        Event: "confirm",
        Guard: func(i *PaymentIntent) error {
            if i.PaymentMethodTypes == nil {
                return ErrNoPaymentMethod
            }
            if time.Now().After(i.ExpiresAt) {
                return ErrIntentExpired
            }
            return nil
        },
        Action: func(i *PaymentIntent) error {
            return createPaymentAttempt(i)
        },
    },
    {
        From:  StateCreated,
        To:    StateCanceled,
        Event: "cancel",
        Guard: func(i *PaymentIntent) error {
            return nil // Always allowed from created
        },
        Action: func(i *PaymentIntent) error {
            i.CanceledAt = timePtr(time.Now())
            return emitEvent("intent.canceled", i)
        },
    },
    // ... all other transitions
}

func (sm *StateMachine) Transition(intent *PaymentIntent, event string) error {
    for _, t := range legalTransitions {
        if t.From == intent.Status && t.Event == event {
            if err := t.Guard(intent); err != nil {
                return fmt.Errorf("guard failed: %w", err)
            }
            
            oldState := intent.Status
            intent.Status = t.To
            intent.UpdatedAt = time.Now()
            
            if err := t.Action(intent); err != nil {
                intent.Status = oldState // Rollback
                return fmt.Errorf("action failed: %w", err)
            }
            
            auditLog(oldState, t.To, event, intent)
            return nil
        }
    }
    
    return fmt.Errorf("illegal transition: %s -> (event: %s)", intent.Status, event)
}
```

### 9.2 Database-Level Enforcement

```sql
-- Trigger to enforce legal transitions
CREATE OR REPLACE FUNCTION enforce_payment_intent_transitions()
RETURNS TRIGGER AS $$
BEGIN
    -- Define legal transitions
    IF OLD.status = 'succeeded' OR OLD.status = 'failed' OR OLD.status = 'canceled' THEN
        RAISE EXCEPTION 'Cannot transition from terminal state: %', OLD.status;
    END IF;
    
    IF OLD.status = 'created' AND NEW.status NOT IN ('processing', 'canceled') THEN
        RAISE EXCEPTION 'Invalid transition from created to %', NEW.status;
    END IF;
    
    IF OLD.status = 'processing' AND NEW.status NOT IN ('succeeded', 'requires_action', 'failed', 'processing') THEN
        RAISE EXCEPTION 'Invalid transition from processing to %', NEW.status;
    END IF;
    
    IF OLD.status = 'requires_action' AND NEW.status NOT IN ('processing', 'failed', 'canceled') THEN
        RAISE EXCEPTION 'Invalid transition from requires_action to %', NEW.status;
    END IF;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_payment_intent_state
    BEFORE UPDATE OF status ON payment_intents
    FOR EACH ROW
    EXECUTE FUNCTION enforce_payment_intent_transitions();
```

---

## 10. Timeout and Expiry Handling

### 10.1 Payment Intent Expiration

- Default expiry: 24 hours from creation
- Background worker checks for expired intents every minute
- Expired intents in 'created' state transition to 'canceled' with reason 'expired'
- Expired intents in 'processing' state: check with provider, then transition appropriately

### 10.2 Authorization Expiry

- Authorized payments must be captured within provider's auth window (typically 5-7 days)
- Background worker checks for expiring authorizations daily
- Merchants notified 24 hours before auth expiry
- Expired authorizations are voided automatically

### 10.3 Provider Timeout Handling

```go
// Provider call with timeout
ctx, cancel := context.WithTimeout(ctx, 30*time.Second)
defer cancel()

response, err := provider.Authorize(ctx, request)
if err != nil {
    if errors.Is(err, context.DeadlineExceeded) {
        // Timeout - check with provider before failing
        status, checkErr := provider.CheckStatus(intent.ProviderReference)
        if checkErr != nil {
            // Cannot determine state - mark for manual review
            return markForReview(attempt, "provider_timeout_unresolved")
        }
        return reconcileWithProviderStatus(attempt, status)
    }
    return handleProviderError(attempt, err)
}
```

---

## 11. Recovery and Reconciliation

### 11.1 Stuck Transaction Recovery

Transactions can become "stuck" if a service crashes mid-transition:

```go
// Periodic scanner for stuck transactions
func RecoverStuckTransactions() {
    // Find attempts in 'processing' state for > 5 minutes
    stuck := db.Query(`
        SELECT * FROM payment_attempts
        WHERE status = 'processing'
        AND started_at < NOW() - INTERVAL '5 minutes'
        FOR UPDATE SKIP LOCKED
    `)
    
    for _, attempt := range stuck {
        // Check with provider for actual status
        providerStatus := provider.CheckStatus(attempt.ProviderReference)
        reconcile(attempt, providerStatus)
    }
}
```

### 11.2 State Reconciliation with Provider

When PAYOS state differs from provider state:

| PAYOS State | Provider State | Action |
|-------------|----------------|--------|
| processing | captured | Update to captured, create Payment |
| processing | failed | Update to failed, check retry eligibility |
| processing | not_found | Mark failed, provider never received request |
| authorized | captured | Update to captured (auto-capture by provider) |
| authorized | voided | Update to canceled |
| captured | refunded | Create refund record, update payment |

### 11.3 Eventual Consistency Guarantees

- All state transitions emit events to Kafka
- Downstream services (ledger, analytics, notifications) process events asynchronously
- If downstream processing fails, event is retried from Kafka
- Periodic consistency checker verifies all states are synchronized
