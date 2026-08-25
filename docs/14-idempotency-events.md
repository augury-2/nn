# Part XVIII: Idempotency and Event Architecture

## 1. Idempotency Design

### 1.1 Overview

Every financial mutation in PAYOS requires an idempotency key. This ensures that network failures, client retries, and duplicate requests never result in duplicate charges, double refunds, or duplicated financial operations. The idempotency system is designed for correctness over performance.

### 1.2 Idempotency Key Format

```
Header: Idempotency-Key: <merchant-provided-value>
Maximum length: 255 characters
Allowed characters: alphanumeric, hyphens, underscores, periods
Examples:
  - order_12345_payment_1
  - 550e8400-e29b-41d4-a716-446655440000
  - charge_req_2024_01_15_001
```

### 1.3 Scope

Idempotency keys are scoped to:
- **Merchant ID** (not organization): Two merchants under the same organization can use the same key independently
- **Endpoint/Operation**: The same key can be used for a payment and a refund without conflict (though this is discouraged for clarity)

### 1.4 Idempotency Key Lifecycle

```
Request with Idempotency-Key arrives
         │
         ▼
┌────────────────────┐
│ Check Redis cache  │ ← Sub-millisecond lookup
└────────┬───────────┘
         │
    ┌────┴────┐
    │         │
    ▼         ▼
  Found     Not Found
    │         │
    ▼         ▼
┌────────┐  ┌──────────────────────┐
│Return  │  │Check PostgreSQL      │ ← Durable store
│cached  │  │(idempotency_records) │
│response│  └──────────┬───────────┘
└────────┘             │
                  ┌────┴────┐
                  │         │
                  ▼         ▼
                Found    Not Found
                  │         │
                  ▼         ▼
            ┌─────────┐  ┌────────────────────┐
            │Return   │  │Create record with  │
            │stored   │  │status='processing' │
            │response │  └────────┬───────────┘
            └─────────┘           │
                                  ▼
                          ┌──────────────────┐
                          │Execute operation │
                          └────────┬─────────┘
                                   │
                              ┌────┴────┐
                              │         │
                              ▼         ▼
                          Success    Failure
                              │         │
                              ▼         ▼
                    ┌──────────────┐ ┌──────────────────┐
                    │Store response│ │Store error       │
                    │status='done' │ │status='failed'   │
                    │TTL=24h cache │ │Allow retry if    │
                    └──────────────┘ │safe to retry     │
                                     └──────────────────┘
```

### 1.5 Idempotency Record Schema

```sql
CREATE TABLE idempotency_records (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    merchant_id     UUID NOT NULL REFERENCES merchants(id),
    idempotency_key VARCHAR(255) NOT NULL,
    endpoint        VARCHAR(100) NOT NULL,
    request_hash    VARCHAR(64) NOT NULL,  -- SHA-256 of request body
    status          VARCHAR(20) NOT NULL,  -- processing, done, failed
    response_code   SMALLINT,
    response_body   JSONB,
    resource_id     UUID,                  -- Created resource ID
    locked_at       TIMESTAMPTZ,           -- Processing lock
    completed_at    TIMESTAMPTZ,
    expires_at      TIMESTAMPTZ NOT NULL,  -- Record expiry (default: created + 24h)
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    
    CONSTRAINT uq_idempotency UNIQUE (merchant_id, idempotency_key, endpoint)
);

CREATE INDEX idx_idempotency_expires ON idempotency_records (expires_at)
    WHERE status != 'done';
```

### 1.6 Request Body Mismatch Handling

If the same idempotency key is sent with a different request body:

```go
func handleIdempotencyCheck(merchantID, key, endpoint string, requestBody []byte) (*IdempotencyResult, error) {
    requestHash := sha256Hex(requestBody)
    
    record, err := getIdempotencyRecord(merchantID, key, endpoint)
    if err != nil {
        return nil, err
    }
    
    if record != nil {
        if record.RequestHash != requestHash {
            // Same key, different body = ERROR
            return nil, &APIError{
                Code:    "idempotency_key_reuse",
                Message: "Idempotency key has already been used with different parameters",
                Status:  422,
            }
        }
        
        switch record.Status {
        case "done":
            return &IdempotencyResult{Cached: true, Response: record.ResponseBody}, nil
        case "processing":
            if time.Since(record.LockedAt) > 5*time.Minute {
                // Stale lock, take over
                return nil, takeOverProcessing(record)
            }
            return nil, &APIError{
                Code:    "request_in_progress",
                Message: "A request with this idempotency key is currently being processed",
                Status:  409,
            }
        case "failed":
            // Allow retry of failed operations
            return nil, retryOperation(record, requestBody)
        }
    }
    
    // New request, create record
    return nil, nil
}
```

### 1.7 Endpoints Requiring Idempotency Keys

| Endpoint | Required | Scope |
|----------|----------|-------|
| POST /v1/payment-intents | Required | merchant_id + key |
| POST /v1/payments/{id}/confirm | Required | merchant_id + key |
| POST /v1/payments/{id}/capture | Required | merchant_id + key |
| POST /v1/refunds | Required | merchant_id + key |
| POST /v1/subscriptions | Required | merchant_id + key |
| POST /v1/invoices | Optional | merchant_id + key |
| GET endpoints | N/A | Reads are naturally idempotent |
| DELETE endpoints | N/A | Deletes are naturally idempotent |

### 1.8 Redis Caching Layer

```go
// Redis structure for fast idempotency lookup
// Key: idem:{merchant_id}:{endpoint}:{idempotency_key}
// Value: JSON {status, response_code, response_body, resource_id}
// TTL: 24 hours

func cacheIdempotencyResult(merchantID, endpoint, key string, result *IdempotencyResult) {
    redisKey := fmt.Sprintf("idem:%s:%s:%s", merchantID, endpoint, key)
    value, _ := json.Marshal(result)
    redis.Set(ctx, redisKey, value, 24*time.Hour)
}
```

---

## 2. Webhook System Architecture

### 2.1 Inbound Webhooks (From Providers)

#### 2.1.1 Webhook Reception Flow

```
Provider Webhook
       │
       ▼
┌──────────────────┐
│ Webhook Endpoint │  /webhooks/{provider_code}
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Raw Storage      │  Store raw payload immediately (durability first)
└────────┬─────────┘
         │
         ▼
┌──────────────────────┐
│ Signature Verification│  Verify HMAC/RSA signature per provider
└────────┬─────────────┘
         │
    ┌────┴────┐
    │         │
    ▼         ▼
  Valid    Invalid
    │         │
    │         ▼
    │    ┌──────────────┐
    │    │Log, alert,   │
    │    │return 401    │
    │    └──────────────┘
    ▼
┌──────────────────┐
│ Deduplication    │  Check (provider_id, event_id)
└────────┬─────────┘
         │
    ┌────┴────┐
    │         │
    ▼         ▼
  New     Duplicate
    │         │
    │         ▼
    │    ┌────────────┐
    │    │Return 200  │  Acknowledge without reprocessing
    │    └────────────┘
    ▼
┌──────────────────┐
│ Publish to Kafka │  webhook.inbound topic
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Return 200 OK    │  Acknowledge receipt to provider
└──────────────────┘
```

#### 2.1.2 Signature Verification Per Provider

```go
type WebhookVerifier interface {
    Verify(payload []byte, headers http.Header) error
}

// Razorpay uses HMAC-SHA256
type RazorpayVerifier struct {
    Secret string
}

func (v *RazorpayVerifier) Verify(payload []byte, headers http.Header) error {
    signature := headers.Get("X-Razorpay-Signature")
    expected := hmacSHA256(payload, v.Secret)
    if !hmac.Equal([]byte(signature), []byte(expected)) {
        return ErrInvalidSignature
    }
    return nil
}

// Stripe uses HMAC-SHA256 with timestamp
type StripeVerifier struct {
    Secret string
}

func (v *StripeVerifier) Verify(payload []byte, headers http.Header) error {
    sigHeader := headers.Get("Stripe-Signature")
    timestamp, signatures := parseStripeSignature(sigHeader)
    
    // Verify timestamp is within tolerance (5 min)
    if time.Since(time.Unix(timestamp, 0)) > 5*time.Minute {
        return ErrWebhookTimestampExpired
    }
    
    signedPayload := fmt.Sprintf("%d.%s", timestamp, string(payload))
    expected := hmacSHA256([]byte(signedPayload), v.Secret)
    
    for _, sig := range signatures {
        if hmac.Equal([]byte(sig), []byte(expected)) {
            return nil
        }
    }
    return ErrInvalidSignature
}
```

#### 2.1.3 Webhook Processing (Kafka Consumer)

```go
func processInboundWebhook(event *WebhookEvent) error {
    // Parse provider-specific payload
    normalizedEvent, err := provider.NormalizeWebhook(event.Payload)
    if err != nil {
        return markFailed(event, err)
    }
    
    // Route to appropriate handler
    switch normalizedEvent.Type {
    case "payment.authorized":
        return handlePaymentAuthorized(normalizedEvent)
    case "payment.captured":
        return handlePaymentCaptured(normalizedEvent)
    case "payment.failed":
        return handlePaymentFailed(normalizedEvent)
    case "refund.processed":
        return handleRefundProcessed(normalizedEvent)
    case "dispute.created":
        return handleDisputeCreated(normalizedEvent)
    case "settlement.processed":
        return handleSettlementProcessed(normalizedEvent)
    default:
        return markProcessed(event, "unhandled_type")
    }
}
```

### 2.2 Outbound Webhooks (To Merchants)

#### 2.2.1 Webhook Event Types

| Event Type | Trigger | Payload |
|-----------|---------|---------|
| payment_intent.created | Payment intent created | PaymentIntent object |
| payment_intent.processing | Attempt started | PaymentIntent + attempt details |
| payment_intent.succeeded | Payment captured | PaymentIntent + Payment object |
| payment_intent.failed | All attempts failed | PaymentIntent + failure details |
| payment.captured | Money collected | Payment object |
| payment.refund.created | Refund initiated | Refund object |
| payment.refund.succeeded | Refund completed | Refund object |
| payment.refund.failed | Refund failed | Refund object + error |
| payment.dispute.created | Dispute opened | Dispute object |
| payment.dispute.updated | Dispute status change | Dispute object |
| payment.dispute.resolved | Dispute resolved | Dispute object + outcome |

#### 2.2.2 Webhook Payload Structure

```json
{
  "id": "evt_01HQXYZ123456789",
  "type": "payment_intent.succeeded",
  "api_version": "2024-01-15",
  "created_at": "2024-01-15T10:30:00Z",
  "data": {
    "object": {
      "id": "pi_01HQXYZ987654321",
      "amount": 100000,
      "currency": "INR",
      "status": "succeeded",
      "payment_method_type": "card",
      "metadata": {}
    },
    "previous_attributes": {
      "status": "processing"
    }
  },
  "merchant_id": "merch_01HQXYZ111111111",
  "idempotency_key": "evt_01HQXYZ123456789"
}
```

#### 2.2.3 Webhook Authentication

Each webhook delivery includes:

```http
POST /your-webhook-endpoint HTTP/1.1
Content-Type: application/json
X-PAYOS-Signature: t=1705312200,v1=5257a869e7ecebeda32affa62cdca3fa51cad7e77a0e56ff536d0ce8e108d8bd
X-PAYOS-Event-ID: evt_01HQXYZ123456789
X-PAYOS-Timestamp: 2024-01-15T10:30:00Z
X-PAYOS-Delivery-Attempt: 1
User-Agent: PAYOS-Webhook/1.0
```

**Signature Generation:**

```go
func signWebhook(payload []byte, secret string, timestamp int64) string {
    signedPayload := fmt.Sprintf("%d.%s", timestamp, string(payload))
    mac := hmac.New(sha256.New, []byte(secret))
    mac.Write([]byte(signedPayload))
    signature := hex.EncodeToString(mac.Sum(nil))
    return fmt.Sprintf("t=%d,v1=%s", timestamp, signature)
}
```

**Merchant Verification (SDK helper):**

```go
// Provided in merchant SDKs
func VerifyWebhookSignature(payload []byte, signature string, secret string, tolerance time.Duration) error {
    parts := parseSignature(signature) // t=...,v1=...
    
    // Check timestamp tolerance (default 5 minutes)
    if time.Since(time.Unix(parts.Timestamp, 0)) > tolerance {
        return ErrWebhookTimestampExpired
    }
    
    // Compute expected signature
    expected := computeHMAC(payload, secret, parts.Timestamp)
    if !hmac.Equal([]byte(parts.V1), []byte(expected)) {
        return ErrInvalidWebhookSignature
    }
    
    return nil
}
```

#### 2.2.4 Delivery with Exponential Backoff

```go
type DeliverySchedule struct {
    MaxAttempts    int
    InitialDelay   time.Duration
    MaxDelay       time.Duration
    BackoffFactor  float64
    JitterPercent  float64
}

var DefaultDeliverySchedule = DeliverySchedule{
    MaxAttempts:   8,
    InitialDelay:  30 * time.Second,
    MaxDelay:      24 * time.Hour,
    BackoffFactor: 2.0,
    JitterPercent: 0.2,
}

// Retry schedule:
// Attempt 1: Immediate
// Attempt 2: ~30 seconds (with jitter)
// Attempt 3: ~1 minute
// Attempt 4: ~2 minutes
// Attempt 5: ~4 minutes
// Attempt 6: ~8 minutes
// Attempt 7: ~16 minutes
// Attempt 8: ~32 minutes
// Total span: ~63 minutes

func calculateNextRetry(attempt int, schedule DeliverySchedule) time.Duration {
    delay := schedule.InitialDelay * time.Duration(math.Pow(schedule.BackoffFactor, float64(attempt-1)))
    if delay > schedule.MaxDelay {
        delay = schedule.MaxDelay
    }
    
    // Add jitter
    jitter := time.Duration(float64(delay) * schedule.JitterPercent * (rand.Float64()*2 - 1))
    return delay + jitter
}
```

#### 2.2.5 Delivery Process

```go
func deliverWebhook(event *EventLog) error {
    payload, _ := json.Marshal(event.Payload)
    
    // Sign payload
    timestamp := time.Now().Unix()
    signature := signWebhook(payload, event.WebhookSecret, timestamp)
    
    // Build request
    req, _ := http.NewRequest("POST", event.WebhookURL, bytes.NewReader(payload))
    req.Header.Set("Content-Type", "application/json")
    req.Header.Set("X-PAYOS-Signature", signature)
    req.Header.Set("X-PAYOS-Event-ID", event.ID)
    req.Header.Set("X-PAYOS-Timestamp", time.Unix(timestamp, 0).Format(time.RFC3339))
    req.Header.Set("X-PAYOS-Delivery-Attempt", strconv.Itoa(event.Attempts+1))
    
    // Deliver with timeout
    client := &http.Client{Timeout: 30 * time.Second}
    resp, err := client.Do(req)
    
    event.Attempts++
    event.LastAttemptAt = timePtr(time.Now())
    
    if err != nil {
        event.LastError = err.Error()
        return scheduleRetry(event)
    }
    
    event.LastResponseCode = intPtr(resp.StatusCode)
    
    // Success: 2xx response
    if resp.StatusCode >= 200 && resp.StatusCode < 300 {
        event.Status = "delivered"
        event.DeliveredAt = timePtr(time.Now())
        return saveEvent(event)
    }
    
    // Failure: schedule retry or exhaust
    if event.Attempts >= DefaultDeliverySchedule.MaxAttempts {
        event.Status = "exhausted"
        moveToDeadLetterQueue(event)
        alertMerchantWebhookFailure(event)
        return saveEvent(event)
    }
    
    return scheduleRetry(event)
}
```

#### 2.2.6 Dead-Letter Queue

Events that exhaust all retry attempts:

```go
type DeadLetterEntry struct {
    EventID       UUID
    MerchantID    UUID
    EventType     string
    Attempts      int
    LastError     string
    LastHTTPCode  int
    Payload       json.RawMessage
    CreatedAt     time.Time
    ExpiresAt     time.Time // 30 days to manually replay
}

// Dead letter queue operations
func moveToDeadLetterQueue(event *EventLog) {
    entry := &DeadLetterEntry{
        EventID:    event.ID,
        MerchantID: event.MerchantID,
        EventType:  event.EventType,
        Attempts:   event.Attempts,
        LastError:  event.LastError,
        Payload:    event.Payload,
        ExpiresAt:  time.Now().Add(30 * 24 * time.Hour),
    }
    db.Create(entry)
    
    // Alert operations team
    alert.Send(AlertWebhookExhausted{
        MerchantID: event.MerchantID,
        EventType:  event.EventType,
        EventID:    event.ID,
    })
}
```

#### 2.2.7 Webhook Replay

Merchants can request replay of events via API or dashboard:

```go
// POST /v1/webhook-events/{event_id}/replay
func replayWebhookEvent(eventID UUID) error {
    event, err := db.GetEventLog(eventID)
    if err != nil {
        return err
    }
    
    // Reset delivery state
    event.Status = "pending"
    event.Attempts = 0
    event.LastAttemptAt = nil
    event.LastResponseCode = nil
    event.LastError = ""
    event.DeliveredAt = nil
    event.NextRetryAt = timePtr(time.Now())
    
    return saveAndEnqueue(event)
}

// POST /v1/webhook-events/replay-range
// Replay all events in a time range (for merchant recovery)
func replayWebhookRange(merchantID UUID, from, to time.Time) (int, error) {
    events, err := db.GetEventLogsByRange(merchantID, from, to)
    if err != nil {
        return 0, err
    }
    
    count := 0
    for _, event := range events {
        if err := replayWebhookEvent(event.ID); err != nil {
            continue // Log error, continue with others
        }
        count++
    }
    return count, nil
}
```

### 2.3 Webhook Observability

```go
// Metrics for webhook system health
var (
    webhookDeliveryTotal = prometheus.NewCounterVec(
        prometheus.CounterOpts{
            Name: "payos_webhook_deliveries_total",
            Help: "Total webhook delivery attempts",
        },
        []string{"merchant_id", "event_type", "status"},
    )
    
    webhookDeliveryLatency = prometheus.NewHistogramVec(
        prometheus.HistogramOpts{
            Name:    "payos_webhook_delivery_duration_seconds",
            Help:    "Webhook delivery latency",
            Buckets: []float64{0.1, 0.5, 1, 2, 5, 10, 30},
        },
        []string{"merchant_id", "status"},
    )
    
    webhookQueueDepth = prometheus.NewGaugeVec(
        prometheus.GaugeOpts{
            Name: "payos_webhook_queue_depth",
            Help: "Number of pending webhook deliveries",
        },
        []string{"status"},
    )
    
    webhookDeadLetterCount = prometheus.NewCounter(
        prometheus.CounterOpts{
            Name: "payos_webhook_dead_letter_total",
            Help: "Events moved to dead letter queue",
        },
    )
)
```

---

## 3. Event Architecture

### 3.1 Event Design Principles

1. **Events are facts:** They describe something that happened, not a command to do something
2. **Events are immutable:** Once published, an event cannot be modified
3. **Events are ordered:** Within a partition (by payment_id), events are strictly ordered
4. **Events are durable:** Published events survive system restarts
5. **Events carry sufficient context:** Consumers can process events without querying other services

### 3.2 Event Schema

```go
type PaymentEvent struct {
    // Envelope
    ID            string    `json:"id"`             // Unique event ID (UUIDv7)
    Type          string    `json:"type"`           // Event type
    Source        string    `json:"source"`         // Producing service
    Version       string    `json:"version"`        // Schema version
    Timestamp     time.Time `json:"timestamp"`      // Event timestamp
    CorrelationID string    `json:"correlation_id"` // Request correlation
    CausationID   string    `json:"causation_id"`   // Causing event ID
    
    // Routing
    OrganizationID string `json:"organization_id"`
    MerchantID     string `json:"merchant_id"`
    
    // Payload
    Data           json.RawMessage `json:"data"`           // Event-specific data
    Metadata       map[string]string `json:"metadata"`     // Additional context
}
```

### 3.3 Event Types

| Event Type | Description | Key Data |
|-----------|-------------|----------|
| payment_intent.created | New payment intent | Intent details |
| payment_intent.confirmed | Payment confirmed by merchant | Payment method |
| payment_attempt.started | Routing decision made, attempt beginning | Provider, routing decision |
| payment_attempt.authorized | Provider authorized payment | Auth code, provider ref |
| payment_attempt.captured | Provider captured payment | Amount, fees |
| payment_attempt.failed | Attempt failed | Error code, category, retryable |
| payment.completed | Successful payment created | Full payment details |
| payment.refund_initiated | Refund requested | Refund details |
| payment.refund_completed | Refund processed | Refund status |
| payment.disputed | Dispute opened | Dispute details |
| routing.decision_made | Routing engine selected provider | All candidates, scores |
| risk.evaluated | Risk assessment complete | Score, signals, decision |
| settlement.received | Settlement file from provider | Settlement summary |
| reconciliation.completed | Reconciliation run finished | Match results |
| ledger.entry_posted | Journal entry created | Entry details |

### 3.4 Event Ordering Guarantees

```go
// Kafka partition key selection ensures ordering
func partitionKey(event *PaymentEvent) string {
    switch {
    case event.Type starts with "payment_intent.":
        return event.Data.PaymentIntentID  // All intent events in same partition
    case event.Type starts with "payment_attempt.":
        return event.Data.PaymentIntentID  // Attempt events ordered with intent
    case event.Type starts with "payment.":
        return event.Data.PaymentIntentID  // Payment events ordered with intent
    case event.Type starts with "settlement.":
        return event.Data.SettlementID     // Settlement events ordered together
    default:
        return event.OrganizationID        // Default: org-level ordering
    }
}
```

### 3.5 Out-of-Order Event Handling

Despite partition-level ordering, consumers may receive events out of order in failure scenarios:

```go
type EventProcessor struct {
    // Track last processed sequence per entity
    lastProcessed map[string]int64 // entity_id -> last sequence number
}

func (p *EventProcessor) ProcessEvent(event *PaymentEvent) error {
    entityID := event.Data.PaymentIntentID
    sequence := event.Metadata["sequence"]
    
    lastSeq := p.lastProcessed[entityID]
    
    if sequence <= lastSeq {
        // Already processed or out of order - check if idempotent
        return p.handleDuplicateOrOutOfOrder(event, lastSeq)
    }
    
    if sequence > lastSeq + 1 {
        // Gap detected - events arrived out of order
        return p.handleGap(event, lastSeq, sequence)
    }
    
    // Normal sequential processing
    err := p.processEvent(event)
    if err == nil {
        p.lastProcessed[entityID] = sequence
    }
    return err
}

func (p *EventProcessor) handleGap(event *PaymentEvent, lastSeq, currentSeq int64) error {
    // Option 1: Buffer and wait (with timeout)
    p.buffer.Add(event)
    
    // Option 2: Process anyway if event is self-sufficient
    if event.IsSelfSufficient() {
        return p.processEvent(event)
    }
    
    // Option 3: Fetch missing events from event store
    missing, err := p.eventStore.GetRange(event.EntityID, lastSeq+1, currentSeq-1)
    if err == nil {
        for _, e := range missing {
            p.processEvent(e)
        }
        return p.processEvent(event)
    }
    
    return fmt.Errorf("gap detected: expected %d, got %d", lastSeq+1, currentSeq)
}
```

### 3.6 Provider State Reconciliation via Events

When a provider webhook arrives that contradicts PAYOS state:

```go
func reconcileProviderState(webhook *NormalizedWebhook, currentState *PaymentAttempt) error {
    // Build reconciliation event
    reconEvent := &ReconciliationEvent{
        PaymentAttemptID: currentState.ID,
        PayOSState:       currentState.Status,
        ProviderState:    webhook.Status,
        ProviderRef:      webhook.ProviderReference,
        Timestamp:        webhook.Timestamp,
    }
    
    switch {
    case currentState.Status == "processing" && webhook.Status == "captured":
        // Provider captured but we don't know yet - update state
        reconEvent.Action = "fast_forward"
        return fastForwardToCapture(currentState, webhook)
        
    case currentState.Status == "captured" && webhook.Status == "refunded":
        // Provider refunded without our knowledge
        reconEvent.Action = "create_refund_record"
        return createUnexpectedRefund(currentState, webhook)
        
    case currentState.Status == "failed" && webhook.Status == "captured":
        // We think it failed but provider says captured!
        reconEvent.Action = "manual_review_required"
        return escalateDiscrepancy(currentState, webhook)
        
    default:
        reconEvent.Action = "no_action"
    }
    
    // Always emit reconciliation event for audit
    publishEvent("reconciliation.provider_state_mismatch", reconEvent)
    return nil
}
```

---

## 4. Event Persistence and Replay

### 4.1 Event Store

All events are persisted to an append-only event store for replay capability:

```sql
CREATE TABLE event_store (
    id              UUID PRIMARY KEY,
    aggregate_type  VARCHAR(50) NOT NULL,   -- payment_intent, payment, settlement
    aggregate_id    UUID NOT NULL,
    sequence_number BIGINT NOT NULL,
    event_type      VARCHAR(100) NOT NULL,
    event_data      JSONB NOT NULL,
    metadata        JSONB NOT NULL DEFAULT '{}',
    correlation_id  UUID,
    causation_id    UUID,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    
    CONSTRAINT uq_event_sequence UNIQUE (aggregate_type, aggregate_id, sequence_number)
);

CREATE INDEX idx_event_store_aggregate ON event_store (aggregate_type, aggregate_id, sequence_number);
CREATE INDEX idx_event_store_type ON event_store (event_type, created_at);
CREATE INDEX idx_event_store_correlation ON event_store (correlation_id);
```

### 4.2 Replay Infrastructure

```go
// Replay events for a specific aggregate (debugging/recovery)
func replayAggregate(aggregateType string, aggregateID UUID) error {
    events, err := eventStore.GetAll(aggregateType, aggregateID)
    if err != nil {
        return err
    }
    
    for _, event := range events {
        if err := processReplayedEvent(event); err != nil {
            return fmt.Errorf("replay failed at sequence %d: %w", event.SequenceNumber, err)
        }
    }
    return nil
}

// Replay events for all aggregates in a time range (disaster recovery)
func replayTimeRange(from, to time.Time, targetTopic string) error {
    cursor := eventStore.Scan(from, to)
    
    for cursor.Next() {
        event := cursor.Event()
        if err := kafka.Publish(targetTopic, event); err != nil {
            return err
        }
    }
    return cursor.Err()
}
```

---

## 5. Consumer Error Handling

### 5.1 Consumer Retry Strategy

```go
type ConsumerConfig struct {
    MaxRetries     int
    InitialBackoff time.Duration
    MaxBackoff     time.Duration
    DeadLetterTopic string
}

func consumeWithRetry(msg *kafka.Message, handler EventHandler, config ConsumerConfig) {
    var lastErr error
    
    for attempt := 0; attempt <= config.MaxRetries; attempt++ {
        err := handler.Handle(msg)
        if err == nil {
            return // Success
        }
        
        lastErr = err
        
        if !isRetryable(err) {
            break // Non-retryable error, go to DLQ
        }
        
        backoff := config.InitialBackoff * time.Duration(math.Pow(2, float64(attempt)))
        if backoff > config.MaxBackoff {
            backoff = config.MaxBackoff
        }
        time.Sleep(backoff)
    }
    
    // All retries exhausted or non-retryable
    publishToDeadLetter(config.DeadLetterTopic, msg, lastErr)
}
```

### 5.2 Poison Message Handling

```go
// Detect and isolate poison messages that repeatedly fail
type PoisonDetector struct {
    failureCount map[string]int
    threshold    int
}

func (pd *PoisonDetector) RecordFailure(msgID string) bool {
    pd.failureCount[msgID]++
    if pd.failureCount[msgID] >= pd.threshold {
        // Poison message detected
        return true
    }
    return false
}
```

---

## 6. Exactly-Once Processing Guarantee

### 6.1 Transactional Outbox Pattern

For events that must be published atomically with database changes:

```go
func capturePayment(tx *sql.Tx, attempt *PaymentAttempt) error {
    // Update attempt state in same transaction
    attempt.Status = "captured"
    if err := tx.SavePaymentAttempt(attempt); err != nil {
        return err
    }
    
    // Write event to outbox in same transaction
    event := &OutboxEvent{
        AggregateType: "payment_attempt",
        AggregateID:   attempt.ID,
        EventType:     "payment_attempt.captured",
        Payload:       serializeEvent(attempt),
    }
    if err := tx.InsertOutboxEvent(event); err != nil {
        return err
    }
    
    return tx.Commit()
    // Outbox publisher will pick up the event and publish to Kafka
}
```

### 6.2 Outbox Publisher

```go
// Background process that publishes outbox events to Kafka
func outboxPublisher() {
    for {
        events := db.Query(`
            SELECT * FROM outbox_events
            WHERE published_at IS NULL
            ORDER BY created_at
            LIMIT 100
            FOR UPDATE SKIP LOCKED
        `)
        
        for _, event := range events {
            if err := kafka.Publish(event.Topic(), event.Payload); err != nil {
                log.Error("outbox publish failed", "event_id", event.ID, "error", err)
                continue
            }
            
            db.Exec("UPDATE outbox_events SET published_at = NOW() WHERE id = $1", event.ID)
        }
        
        time.Sleep(100 * time.Millisecond)
    }
}
```

### 6.3 Idempotent Consumers

```go
// Consumer tracks processed event IDs
func idempotentConsumer(event *PaymentEvent) error {
    // Check if already processed
    processed, err := db.Exec(`
        INSERT INTO processed_events (event_id, consumer_group, processed_at)
        VALUES ($1, $2, NOW())
        ON CONFLICT (event_id, consumer_group) DO NOTHING
    `, event.ID, consumerGroup)
    
    if processed.RowsAffected() == 0 {
        // Already processed, skip
        return nil
    }
    
    // Process event
    return processEvent(event)
}
```

---

## 7. Event-Driven Consistency

### 7.1 Saga Pattern for Multi-Service Operations

For operations spanning multiple services (e.g., refund requires payment service + ledger service + provider adapter):

```go
type RefundSaga struct {
    Steps []SagaStep
}

var refundSagaSteps = []SagaStep{
    {
        Name:       "validate_refund",
        Execute:    validateRefundAmount,
        Compensate: nil, // Nothing to undo
    },
    {
        Name:       "reserve_in_ledger",
        Execute:    reserveRefundInLedger,
        Compensate: releaseRefundReservation,
    },
    {
        Name:       "process_with_provider",
        Execute:    processRefundWithProvider,
        Compensate: cancelProviderRefund,
    },
    {
        Name:       "finalize_ledger",
        Execute:    finalizeRefundLedger,
        Compensate: reverseLedgerEntry,
    },
    {
        Name:       "notify_merchant",
        Execute:    sendRefundWebhook,
        Compensate: nil, // Notification is best-effort
    },
}
```

### 7.2 Consistency Checker

Periodic background job that verifies event-driven state is consistent:

```go
func consistencyChecker() {
    // Check: Every captured payment has a corresponding ledger entry
    mismatches := db.Query(`
        SELECT p.id FROM payments p
        LEFT JOIN journal_entries je ON je.reference_type = 'payment' AND je.reference_id = p.id
        WHERE p.status = 'captured' AND je.id IS NULL
        AND p.created_at < NOW() - INTERVAL '5 minutes'
    `)
    
    for _, mismatch := range mismatches {
        alert.Send(AlertConsistencyMismatch{
            Type:       "missing_ledger_entry",
            ResourceID: mismatch.ID,
        })
        // Attempt automatic repair
        repairMissingLedgerEntry(mismatch.ID)
    }
}
```
