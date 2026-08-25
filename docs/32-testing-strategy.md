# Part XLIX: Testing Strategy

## 1. Testing Philosophy

Payment systems demand the highest level of testing confidence. A single bug can result in financial loss, duplicate charges, or data corruption. The testing strategy is designed around the principle: **no financial operation goes untested**.

### Test Pyramid for PAYOS

```
         ╱╲
        ╱  ╲         E2E Tests (5%)
       ╱    ╲        Browser-based, full stack
      ╱──────╲
     ╱        ╲      Integration Tests (25%)
    ╱          ╲     Service + DB + Provider mocks
   ╱────────────╲
  ╱              ╲   Unit Tests (70%)
 ╱                ╲  Pure logic, no I/O
╱──────────────────╲
```

---

## 2. Unit Tests

### 2.1 Scope

- State machine transitions (all legal and illegal)
- Amount calculations (fees, refund limits, currency conversion)
- Routing rule evaluation
- Risk scoring logic
- Request/response validation
- Idempotency key handling (logic only)
- Error classification
- Provider response normalization

### 2.2 Guidelines

- Every function with business logic must have unit tests
- Table-driven tests for functions with multiple scenarios
- No database, no Redis, no HTTP calls
- Mocked interfaces for dependencies
- Target: 90%+ code coverage on business logic packages
- Must run in < 30 seconds for the entire suite

### 2.3 Example: State Machine Tests

```go
func TestPaymentIntentStateMachine(t *testing.T) {
    tests := []struct {
        name        string
        currentState PaymentIntentState
        event       string
        expectState PaymentIntentState
        expectError bool
    }{
        // Legal transitions
        {"created to processing", StateCreated, "confirm", StateProcessing, false},
        {"created to canceled", StateCreated, "cancel", StateCanceled, false},
        {"processing to succeeded", StateProcessing, "captured", StateSucceeded, false},
        {"processing to failed", StateProcessing, "failed", StateFailed, false},
        {"processing to requires_action", StateProcessing, "action_required", StateRequiresAction, false},
        
        // Illegal transitions
        {"succeeded to anything", StateSucceeded, "cancel", "", true},
        {"failed to anything", StateFailed, "confirm", "", true},
        {"canceled to anything", StateCanceled, "confirm", "", true},
        {"created to succeeded directly", StateCreated, "captured", "", true},
        {"processing to created", StateProcessing, "reset", "", true},
    }
    
    for _, tt := range tests {
        t.Run(tt.name, func(t *testing.T) {
            sm := NewStateMachine()
            intent := &PaymentIntent{Status: tt.currentState}
            err := sm.Transition(intent, tt.event)
            
            if tt.expectError {
                assert.Error(t, err)
                assert.Equal(t, tt.currentState, intent.Status) // State unchanged
            } else {
                assert.NoError(t, err)
                assert.Equal(t, tt.expectState, intent.Status)
            }
        })
    }
}
```

---

## 3. Integration Tests

### 3.1 Scope

- Full payment flow (create intent -> confirm -> capture)
- Database operations (CRUD, constraints, triggers)
- Redis operations (idempotency, locking)
- Kafka event production and consumption
- Provider adapter with mock HTTP server
- Webhook reception and processing
- Reconciliation pipeline

### 3.2 Infrastructure

```yaml
# docker-compose.test.yml
services:
  postgres:
    image: postgres:16
    environment:
      POSTGRES_DB: payos_test
    ports: ["5433:5432"]
    
  redis:
    image: redis:7
    ports: ["6380:6379"]
    
  kafka:
    image: confluentinc/cp-kafka:7.5.0
    ports: ["9093:9092"]
    
  mock-provider:
    build: ./tests/mock-provider
    ports: ["8081:8080"]
```

### 3.3 Example: Full Payment Flow

```go
func TestFullPaymentFlow(t *testing.T) {
    ctx := context.Background()
    
    // Setup: Create merchant with provider account
    merchant := createTestMerchant(t)
    providerAccount := connectTestProvider(t, merchant.ID, "razorpay")
    
    // Step 1: Create payment intent
    intent, err := paymentService.CreateIntent(ctx, &CreateIntentRequest{
        MerchantID:    merchant.ID,
        Amount:        100000,
        Currency:      "INR",
        Methods:       []string{"card"},
        IdempotencyKey: "test-flow-001",
    })
    require.NoError(t, err)
    assert.Equal(t, "created", intent.Status)
    
    // Step 2: Confirm payment
    result, err := paymentService.ConfirmPayment(ctx, intent.ID, &ConfirmRequest{
        PaymentMethod: &PaymentMethodInput{
            Type: "card",
            Card: &CardInput{Token: "tok_test_success"},
        },
    })
    require.NoError(t, err)
    assert.Equal(t, "succeeded", result.Status)
    
    // Step 3: Verify payment record created
    payment, err := paymentService.GetPayment(ctx, result.PaymentID)
    require.NoError(t, err)
    assert.Equal(t, int64(100000), payment.Amount)
    assert.Equal(t, "captured", payment.Status)
    
    // Step 4: Verify routing decision recorded
    decisions, err := routingService.GetDecisions(ctx, intent.ID)
    require.NoError(t, err)
    assert.Len(t, decisions, 1)
    assert.Equal(t, "razorpay", decisions[0].ProviderSelected)
    
    // Step 5: Verify event emitted
    events := consumeEvents(t, "payment.events", 5*time.Second)
    assert.Contains(t, eventTypes(events), "payment_intent.succeeded")
    
    // Step 6: Verify idempotency (same request returns same result)
    duplicate, err := paymentService.CreateIntent(ctx, &CreateIntentRequest{
        MerchantID:    merchant.ID,
        Amount:        100000,
        Currency:      "INR",
        Methods:       []string{"card"},
        IdempotencyKey: "test-flow-001",
    })
    require.NoError(t, err)
    assert.Equal(t, intent.ID, duplicate.ID) // Same intent returned
}
```

---

## 4. Contract Tests

### 4.1 Purpose

Verify that provider adapters correctly implement the expected API contract, even as provider APIs evolve.

### 4.2 Implementation

```go
// Contract: Every provider adapter must pass these tests
func RunProviderContractTests(t *testing.T, adapter ProviderAdapter, mockServer *httptest.Server) {
    t.Run("Authorize succeeds with valid card", func(t *testing.T) {
        resp, err := adapter.Authorize(ctx, &AuthorizeRequest{
            Amount:   100000,
            Currency: "INR",
            Method:   "card",
            Card:     &CardDetails{Token: "tok_success"},
        })
        require.NoError(t, err)
        assert.NotEmpty(t, resp.ProviderReference)
        assert.Equal(t, "authorized", resp.Status)
    })
    
    t.Run("Authorize returns decline for insufficient funds", func(t *testing.T) {
        resp, err := adapter.Authorize(ctx, &AuthorizeRequest{
            Amount: 100000,
            Currency: "INR",
            Method: "card",
            Card: &CardDetails{Token: "tok_insufficient_funds"},
        })
        require.NoError(t, err)
        assert.Equal(t, "failed", resp.Status)
        assert.Equal(t, "insufficient_funds", resp.FailureCode)
        assert.True(t, resp.IsRetryable == false)
    })
    
    t.Run("Refund succeeds for captured payment", func(t *testing.T) {
        // ...
    })
    
    t.Run("Webhook signature verification works", func(t *testing.T) {
        payload := []byte(`{"event":"payment.captured"}`)
        signature := generateTestSignature(payload, adapter.WebhookSecret())
        err := adapter.VerifyWebhook(payload, mockHeaders(signature))
        require.NoError(t, err)
    })
    
    t.Run("Webhook signature rejects invalid signature", func(t *testing.T) {
        payload := []byte(`{"event":"payment.captured"}`)
        err := adapter.VerifyWebhook(payload, mockHeaders("invalid"))
        require.Error(t, err)
    })
}
```

---

## 5. Provider Sandbox Tests

### 5.1 Purpose

Test against actual provider sandbox environments to catch API changes, behavior differences, and integration issues.

### 5.2 Execution

- Run daily (automated, not blocking CI)
- Use provider-specific test credentials
- Verify: card payments, UPI, refunds, webhooks
- Alert on failure (provider may have changed API)

```go
// +build sandbox

func TestRazorpaySandbox(t *testing.T) {
    if os.Getenv("RAZORPAY_TEST_KEY") == "" {
        t.Skip("Razorpay sandbox credentials not configured")
    }
    
    adapter := razorpay.NewAdapter(razorpay.Config{
        KeyID:     os.Getenv("RAZORPAY_TEST_KEY"),
        KeySecret: os.Getenv("RAZORPAY_TEST_SECRET"),
        BaseURL:   "https://api.razorpay.com/v1",
    })
    
    t.Run("Create and capture payment", func(t *testing.T) {
        // Create order
        // Authorize with test card
        // Capture
        // Verify status
    })
}
```

---

## 6. End-to-End Tests

### 6.1 Scope

Full system tests from API call to webhook delivery, including all services.

### 6.2 Scenarios

```go
func TestE2E_CompletePaymentJourney(t *testing.T) {
    // 1. Create merchant via API
    // 2. Create payment intent
    // 3. Confirm with card
    // 4. Verify success response
    // 5. Verify webhook delivered to test endpoint
    // 6. Verify transaction visible in dashboard API
    // 7. Create refund
    // 8. Verify refund webhook delivered
    // 9. Verify ledger entries balance
}

func TestE2E_FailoverRecovery(t *testing.T) {
    // 1. Configure routing: Provider A (primary), Provider B (fallback)
    // 2. Inject failure into Provider A mock
    // 3. Submit payment
    // 4. Verify: attempted on A, failed, retried on B, succeeded
    // 5. Verify: routing decision shows failover
    // 6. Verify: merchant webhook shows success (not the intermediate failure)
}
```

---

## 7. Security Tests

### 7.1 Automated Security Scans

| Test | Tool | Frequency |
|------|------|-----------|
| SQL Injection | Custom test suite + sqlmap | Every PR |
| XSS | N/A (API only, no HTML rendering) | N/A |
| Authentication bypass | Custom test suite | Every PR |
| Authorization (IDOR) | Custom test suite | Every PR |
| Rate limit bypass | Custom test suite | Weekly |
| Webhook forgery | Custom test suite | Every PR |
| Input validation | Fuzz testing (go-fuzz) | Nightly |

### 7.2 Security Test Examples

```go
func TestSecurity_CrossMerchantAccess(t *testing.T) {
    merchantA := createTestMerchant(t)
    merchantB := createTestMerchant(t)
    
    // Create payment for Merchant A
    intent := createIntent(t, merchantA.APIKey, 100000)
    
    // Merchant B should NOT be able to access Merchant A's payment
    _, err := getIntent(t, merchantB.APIKey, intent.ID)
    assert.Equal(t, 404, httpStatus(err)) // Not 403 (don't reveal existence)
}

func TestSecurity_WebhookSignatureRequired(t *testing.T) {
    // Webhook without signature should be rejected
    resp := sendWebhook(t, "/webhooks/razorpay", payload, nil)
    assert.Equal(t, 401, resp.StatusCode)
    
    // Webhook with invalid signature should be rejected
    resp = sendWebhook(t, "/webhooks/razorpay", payload, "invalid-sig")
    assert.Equal(t, 401, resp.StatusCode)
}
```

---

## 8. Load Tests

### 8.1 Scenarios

| Scenario | Target | Duration | Acceptance |
|----------|--------|----------|------------|
| Sustained load | 100 TPS | 1 hour | P99 < 3s, 0% errors |
| Spike test | 0 -> 500 TPS in 1 min | 10 min | No crashes, graceful degradation |
| Soak test | 50 TPS | 24 hours | No memory leaks, no degradation |
| Provider failure under load | 100 TPS, provider fails at T+5min | 30 min | Failover < 5s, no lost payments |

### 8.2 Implementation

```go
// k6 load test script
import http from 'k6/http';
import { check, sleep } from 'k6';

export let options = {
    stages: [
        { duration: '2m', target: 50 },   // Ramp up
        { duration: '5m', target: 100 },  // Sustained
        { duration: '2m', target: 200 },  // Peak
        { duration: '2m', target: 0 },    // Ramp down
    ],
    thresholds: {
        http_req_duration: ['p(99)<3000'],
        http_req_failed: ['rate<0.001'],
    },
};

export default function() {
    let payload = JSON.stringify({
        amount: Math.floor(Math.random() * 1000000) + 100,
        currency: 'INR',
        payment_method_types: ['card'],
        idempotency_key: `load-test-${__VU}-${__ITER}`,
    });
    
    let res = http.post(`${BASE_URL}/v1/payment-intents`, payload, {
        headers: {
            'Authorization': `Bearer ${API_KEY}`,
            'Content-Type': 'application/json',
            'Idempotency-Key': `load-test-${__VU}-${__ITER}`,
        },
    });
    
    check(res, {
        'status is 201': (r) => r.status === 201,
        'has id': (r) => JSON.parse(r.body).id !== undefined,
    });
    
    sleep(0.1);
}
```

---

## 9. Chaos Tests

### 9.1 Scenarios

| Scenario | Method | Expected Outcome |
|----------|--------|-----------------|
| Kill random pod | kubectl delete pod | No customer-visible impact |
| Database primary failover | Terminate RDS instance | Auto-failover < 2 min, no data loss |
| Redis node failure | Terminate ElastiCache node | Fallback to DB idempotency |
| Network partition | Security group modification | Graceful degradation |
| Provider complete outage | Block outbound to provider | 100% failover to alternatives |
| Disk full simulation | Fill EBS volume | Alert fires, graceful shutdown |
| Clock skew | NTP manipulation | Idempotency still works |

---

## 10. Failover Tests

### 10.1 Provider Failover

```go
func TestFailover_ProviderTimeout(t *testing.T) {
    // Configure mock: Provider A responds with 30s delay (timeout)
    mockProviderA.SetLatency(30 * time.Second)
    
    // Submit payment
    result := submitPayment(t, 100000, "INR")
    
    // Verify: Payment succeeded via Provider B
    assert.Equal(t, "succeeded", result.Status)
    assert.Equal(t, "provider_b", result.Provider)
    assert.Equal(t, 2, result.AttemptCount)
    
    // Verify: First attempt recorded as timeout
    attempts := getAttempts(t, result.IntentID)
    assert.Equal(t, "failed", attempts[0].Status)
    assert.Equal(t, "timeout", attempts[0].FailureCategory)
}
```

---

## 11. Reconciliation Tests

### 11.1 Financial Correctness Tests

```go
func TestReconciliation_LedgerBalance(t *testing.T) {
    // Process 100 payments
    for i := 0; i < 100; i++ {
        processPayment(t, int64(1000*(i+1)))
    }
    
    // Verify: Ledger is balanced
    trialBalance := getLedgerTrialBalance(t)
    assert.Equal(t, trialBalance.TotalDebits, trialBalance.TotalCredits)
    
    // Verify: Merchant balance = sum of captured - sum of fees
    merchantBalance := getMerchantBalance(t, merchantID)
    expectedBalance := sumCaptured - sumFees
    assert.Equal(t, expectedBalance, merchantBalance)
}

func TestReconciliation_SettlementMatching(t *testing.T) {
    // Process 50 payments
    payments := processPayments(t, 50)
    
    // Simulate settlement from provider
    settlement := simulateSettlement(t, payments)
    
    // Run reconciliation
    result := runReconciliation(t, settlement)
    
    // Verify: All transactions matched
    assert.Equal(t, 50, result.MatchedCount)
    assert.Equal(t, 0, result.UnmatchedCount)
    assert.Equal(t, int64(0), result.DiscrepancyAmount)
}
```

---

## 12. Critical Test Scenarios

### 12.1 Double-Processing Prevention

| Scenario | Test |
|----------|------|
| Duplicate payment request | Same idempotency key returns same result |
| Duplicate webhook | Same event_id processed only once |
| Double capture | Second capture returns existing result |
| Double refund | Refund exceeding payment amount rejected |
| Duplicate retry | Only one retry created despite multiple signals |
| Duplicate settlement | Same settlement file rejected on second import |

### 12.2 Edge Cases

| Scenario | Test |
|----------|------|
| Out-of-order webhook | Payment captured webhook arrives before authorized |
| Provider timeout + late success | We timeout, provider eventually succeeds |
| Partial failure | First attempt partially processed (auth but no capture) |
| Network timeout on our side | Client never receives response, retries |
| Database retry | Serialization failure on concurrent update |
| Provider switch mid-3DS | 3DS started on Provider A, completes differently |
| Settlement mismatch | Provider reports different amount than we recorded |

---

## 13. Test Environment Management

### 13.1 Test Data

- Test database seeded with standard merchants, providers, routing rules
- Factory functions create test entities with realistic data
- Each test uses isolated data (no cross-test dependencies)
- Cleanup runs after each test (or use transactions with rollback)

### 13.2 CI/CD Integration

```yaml
# .github/workflows/test.yml
jobs:
  unit-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-go@v5
        with: { go-version: '1.22' }
      - run: go test ./... -short -race -coverprofile=coverage.out
      - run: go tool cover -func=coverage.out | tail -1

  integration-tests:
    runs-on: ubuntu-latest
    services:
      postgres: { image: postgres:16, ... }
      redis: { image: redis:7, ... }
    steps:
      - run: go test ./... -run Integration -v -timeout 300s

  security-tests:
    runs-on: ubuntu-latest
    steps:
      - run: gosec ./...
      - run: go test ./... -run Security -v
```

### 13.3 Test Coverage Requirements

| Package | Minimum Coverage | Critical Path |
|---------|-----------------|---------------|
| payment (state machine) | 95% | Yes |
| routing (engine) | 90% | Yes |
| idempotency | 95% | Yes |
| ledger | 95% | Yes |
| provider adapters | 85% | Yes |
| API handlers | 80% | Yes |
| dashboard BFF | 70% | No |
| utilities | 60% | No |
