# Parts XXV & XXVI: API Design and SDK Strategy

## 1. API Design Principles

1. **RESTful:** Resources are nouns, actions are HTTP verbs. Predictable URL structure.
2. **JSON:** All request and response bodies are JSON. Content-Type: application/json.
3. **Idempotent:** All mutating operations require Idempotency-Key header.
4. **Versioned:** URL-based versioning (/v1/) with backward compatibility commitments.
5. **Consistent:** Uniform response structure, error format, and pagination across all endpoints.
6. **Documented:** OpenAPI 3.1 specification as the source of truth.

---

## 2. Authentication Model

### 2.1 API Key Authentication

```http
# Secret key (server-to-server)
Authorization: Bearer sk_live_aBcDeFgHiJkLmNoPqRsTuVwXyZ123456

# Publishable key (client-side, limited operations)
Authorization: Bearer pk_live_aBcDeFgHiJkLmNoPqRsTuVwXyZ123456
```

**Key Format:**
- `sk_live_` - Secret live key (full API access)
- `sk_test_` - Secret test key (sandbox only)
- `pk_live_` - Publishable live key (create intents, confirm payments)
- `pk_test_` - Publishable test key (sandbox, client-side)

**Key Properties:**
- 48 characters total (8 prefix + 40 random)
- Base62 encoding (alphanumeric)
- Secret keys: never exposed to client-side code
- Publishable keys: safe for browser/mobile embedding

### 2.2 OAuth 2.0 (Dashboard and Partner Access)

```
Grant Type: Authorization Code + PKCE
Token Type: JWT (short-lived, 1 hour)
Refresh Token: Opaque, 30-day expiry
Scopes: payments:read, payments:write, refunds:write, merchants:read, analytics:read
```

### 2.3 Webhook Signature Verification

```
X-PAYOS-Signature: t=1705312200,v1=5257a869e7ecebeda32affa62cdca3fa51cad7e77a0e56ff536d0ce8e108d8bd
```

---

## 3. Error Code Taxonomy

### 3.1 Error Response Format

```json
{
  "error": {
    "type": "invalid_request_error",
    "code": "amount_too_small",
    "message": "Amount must be at least 100 (INR 1.00)",
    "param": "amount",
    "doc_url": "https://docs.payos.in/errors/amount_too_small",
    "request_id": "req_01HQXYZ123456789"
  }
}
```

### 3.2 Error Types

| Type | HTTP Status | Description |
|------|------------|-------------|
| `invalid_request_error` | 400 | Request has invalid parameters |
| `authentication_error` | 401 | Invalid or missing API key |
| `permission_error` | 403 | Key does not have required permission |
| `not_found_error` | 404 | Requested resource does not exist |
| `conflict_error` | 409 | Request conflicts with current state |
| `idempotency_error` | 422 | Idempotency key reused with different params |
| `rate_limit_error` | 429 | Too many requests |
| `api_error` | 500 | Internal server error |
| `provider_error` | 502 | Payment provider returned an error |
| `service_unavailable` | 503 | Service temporarily unavailable |

### 3.3 Payment-Specific Error Codes

| Code | Description | Retryable |
|------|-------------|-----------|
| `card_declined` | Card was declined by issuer | Sometimes |
| `insufficient_funds` | Customer has insufficient funds | No (customer action needed) |
| `expired_card` | Card has expired | No |
| `incorrect_cvv` | CVV verification failed | No (customer action needed) |
| `processing_error` | Generic processing error | Yes |
| `provider_timeout` | Provider did not respond in time | Yes |
| `provider_unavailable` | Provider is currently unavailable | Yes |
| `fraud_detected` | Transaction flagged as fraudulent | No |
| `amount_exceeds_limit` | Amount exceeds configured limit | No |
| `currency_not_supported` | Currency not supported for this method | No |
| `duplicate_transaction` | Duplicate detected | No |
| `authentication_required` | 3DS/OTP required | Customer action needed |

---

## 4. API Versioning Strategy

- **URL-based:** `/v1/payment-intents`, `/v2/payment-intents` (future)
- **Backward Compatible:** Non-breaking changes within a version (new optional fields, new endpoints)
- **Breaking Changes:** New major version required for: removing fields, changing field types, changing required fields
- **Deprecation:** 12-month deprecation notice before removing a version
- **Header Override:** `PAYOS-Version: 2024-01-15` for pinning to a specific API revision within v1

---

## 5. Pagination

### 5.1 Cursor-Based Pagination

```http
GET /v1/payments?limit=20&starting_after=pay_01HQXYZ

Response:
{
  "data": [...],
  "has_more": true,
  "next_cursor": "pay_01HQXYZ999"
}
```

### 5.2 Parameters

| Parameter | Type | Default | Max | Description |
|-----------|------|---------|-----|-------------|
| `limit` | integer | 20 | 100 | Number of items per page |
| `starting_after` | string | null | - | Cursor: return items after this ID |
| `ending_before` | string | null | - | Cursor: return items before this ID |

---

## 6. Rate Limiting

### 6.1 Rate Limit Tiers

| Tier | Limit | Burst | Scope |
|------|-------|-------|-------|
| Startup | 100 req/min | 20 req/sec burst | Per API key |
| Growth | 500 req/min | 50 req/sec burst | Per API key |
| Enterprise | 2000 req/min | 200 req/sec burst | Per API key |
| Webhook receive | 10000 req/min | - | Per provider |

### 6.2 Rate Limit Headers

```http
X-RateLimit-Limit: 500
X-RateLimit-Remaining: 423
X-RateLimit-Reset: 1705312260
Retry-After: 30  (only on 429 responses)
```

---

## 7. Complete API Specification

### 7.1 Payment Intents

#### Create Payment Intent

```http
POST /v1/payment-intents
Authorization: Bearer sk_live_...
Idempotency-Key: order_12345_payment
Content-Type: application/json

{
  "amount": 100000,
  "currency": "INR",
  "payment_method_types": ["card", "upi", "netbanking"],
  "description": "Order #12345",
  "statement_descriptor": "MYSTORE ORDER",
  "capture_method": "automatic",
  "customer_id": "cus_01HQXYZ",
  "metadata": {
    "order_id": "12345",
    "customer_email": "john@example.com"
  },
  "return_url": "https://mystore.com/payment/complete"
}

Response: 201 Created
{
  "id": "pi_01HQXYZ123456789",
  "object": "payment_intent",
  "amount": 100000,
  "currency": "INR",
  "status": "created",
  "payment_method_types": ["card", "upi", "netbanking"],
  "description": "Order #12345",
  "statement_descriptor": "MYSTORE ORDER",
  "capture_method": "automatic",
  "customer_id": "cus_01HQXYZ",
  "metadata": {"order_id": "12345", "customer_email": "john@example.com"},
  "return_url": "https://mystore.com/payment/complete",
  "created_at": "2024-01-15T10:30:00Z",
  "expires_at": "2024-01-16T10:30:00Z",
  "livemode": true
}
```

#### Get Payment Intent

```http
GET /v1/payment-intents/{id}
Authorization: Bearer sk_live_...

Response: 200 OK
{
  "id": "pi_01HQXYZ123456789",
  "object": "payment_intent",
  "amount": 100000,
  "currency": "INR",
  "status": "succeeded",
  "payment_method_types": ["card", "upi", "netbanking"],
  "latest_attempt": {
    "id": "pa_01HQXYZ987654321",
    "provider": "razorpay",
    "status": "captured",
    "payment_method": {
      "type": "card",
      "card": {
        "brand": "visa",
        "last4": "4242",
        "exp_month": 12,
        "exp_year": 2025
      }
    }
  },
  "payment_id": "pay_01HQXYZ111111111",
  "created_at": "2024-01-15T10:30:00Z"
}
```

#### List Payment Intents

```http
GET /v1/payment-intents?limit=20&status=succeeded&created_after=2024-01-01T00:00:00Z
Authorization: Bearer sk_live_...

Response: 200 OK
{
  "object": "list",
  "data": [...],
  "has_more": true,
  "next_cursor": "pi_01HQXYZ..."
}
```

### 7.2 Payment Confirmation and Capture

#### Confirm Payment

```http
POST /v1/payments/{payment_intent_id}/confirm
Authorization: Bearer sk_live_...
Idempotency-Key: confirm_pi_01HQXYZ

{
  "payment_method": {
    "type": "card",
    "card": {
      "token": "tok_01HQXYZ"  // Provider-issued token
    }
  },
  "return_url": "https://mystore.com/payment/3ds-complete"
}

Response: 200 OK
{
  "id": "pi_01HQXYZ123456789",
  "status": "processing",
  "latest_attempt": {
    "id": "pa_01HQXYZ",
    "status": "processing",
    "provider": "razorpay"
  }
}
```

#### Capture Payment (Manual Capture)

```http
POST /v1/payments/{payment_intent_id}/capture
Authorization: Bearer sk_live_...
Idempotency-Key: capture_pi_01HQXYZ

{
  "amount": 100000  // Optional: partial capture
}

Response: 200 OK
{
  "id": "pi_01HQXYZ123456789",
  "status": "succeeded",
  "payment_id": "pay_01HQXYZ111111111"
}
```

### 7.3 Refunds

#### Create Refund

```http
POST /v1/refunds
Authorization: Bearer sk_live_...
Idempotency-Key: refund_pay_01HQXYZ_1

{
  "payment_id": "pay_01HQXYZ111111111",
  "amount": 50000,
  "reason": "requested_by_customer",
  "metadata": {
    "support_ticket": "TICKET-456"
  }
}

Response: 201 Created
{
  "id": "ref_01HQXYZ222222222",
  "object": "refund",
  "payment_id": "pay_01HQXYZ111111111",
  "amount": 50000,
  "currency": "INR",
  "status": "pending",
  "reason": "requested_by_customer",
  "created_at": "2024-01-15T14:00:00Z"
}
```

#### List Refunds

```http
GET /v1/refunds?payment_id=pay_01HQXYZ&limit=10
Authorization: Bearer sk_live_...
```

### 7.4 Providers

#### List Providers

```http
GET /v1/providers
Authorization: Bearer sk_live_...

Response: 200 OK
{
  "object": "list",
  "data": [
    {
      "id": "prov_01HQXYZ",
      "code": "razorpay",
      "name": "Razorpay",
      "status": "active",
      "supported_methods": ["card", "upi", "netbanking", "wallet"],
      "health": {
        "success_rate_5m": 0.973,
        "latency_p50_ms": 450,
        "latency_p99_ms": 2100
      }
    }
  ]
}
```

### 7.5 Health Check

```http
GET /v1/health
# No authentication required

Response: 200 OK
{
  "status": "healthy",
  "version": "1.2.3",
  "services": {
    "database": "healthy",
    "redis": "healthy",
    "kafka": "healthy"
  },
  "timestamp": "2024-01-15T10:30:00Z"
}
```

### 7.6 Routing Rules

#### Create Routing Rule

```http
POST /v1/routing-rules
Authorization: Bearer sk_live_...
Idempotency-Key: rule_create_1

{
  "name": "UPI Priority Routing",
  "strategy": "weighted",
  "priority": 10,
  "conditions": {
    "payment_method_types": ["upi"],
    "amount_range": {"min": 100, "max": 10000000}
  },
  "provider_config": {
    "razorpay": {"weight": 60},
    "cashfree": {"weight": 40}
  },
  "fallback_config": {
    "payu": {"weight": 100}
  }
}

Response: 201 Created
{
  "id": "rule_01HQXYZ",
  "name": "UPI Priority Routing",
  "status": "active",
  "strategy": "weighted",
  "priority": 10,
  "conditions": {...},
  "provider_config": {...},
  "fallback_config": {...},
  "created_at": "2024-01-15T10:30:00Z"
}
```

#### List Routing Decisions

```http
GET /v1/routing-decisions?payment_intent_id=pi_01HQXYZ
Authorization: Bearer sk_live_...

Response: 200 OK
{
  "object": "list",
  "data": [
    {
      "id": "rd_01HQXYZ",
      "payment_intent_id": "pi_01HQXYZ",
      "strategy_used": "weighted",
      "provider_selected": "razorpay",
      "candidates": [
        {"provider": "razorpay", "score": 0.87, "success_prob": 0.96},
        {"provider": "cashfree", "score": 0.82, "success_prob": 0.93}
      ],
      "is_retry": false,
      "created_at": "2024-01-15T10:30:00Z"
    }
  ]
}
```

### 7.7 Transactions

```http
GET /v1/transactions?limit=50&created_after=2024-01-01
Authorization: Bearer sk_live_...

Response: 200 OK
{
  "object": "list",
  "data": [
    {
      "id": "pay_01HQXYZ",
      "object": "payment",
      "amount": 100000,
      "currency": "INR",
      "status": "captured",
      "payment_method_type": "card",
      "provider": "razorpay",
      "fee": 2000,
      "net_amount": 98000,
      "captured_at": "2024-01-15T10:30:05Z"
    }
  ],
  "has_more": true,
  "next_cursor": "pay_01HQXYZ999"
}
```

### 7.8 Settlements

```http
GET /v1/settlements?status=pending
Authorization: Bearer sk_live_...

Response: 200 OK
{
  "object": "list",
  "data": [
    {
      "id": "stl_01HQXYZ",
      "provider": "razorpay",
      "gross_amount": 5000000,
      "fee_amount": 100000,
      "net_amount": 4900000,
      "currency": "INR",
      "transaction_count": 150,
      "settlement_date": "2024-01-17",
      "status": "pending",
      "reconciliation_status": "pending"
    }
  ]
}
```

### 7.9 Subscriptions

```http
POST /v1/subscriptions
Authorization: Bearer sk_live_...
Idempotency-Key: sub_create_cus123

{
  "customer_id": "cus_01HQXYZ",
  "plan_id": "premium_monthly",
  "amount": 99900,
  "currency": "INR",
  "interval": "monthly",
  "payment_method_id": "pm_01HQXYZ"
}

Response: 201 Created
{
  "id": "sub_01HQXYZ",
  "object": "subscription",
  "customer_id": "cus_01HQXYZ",
  "status": "active",
  "amount": 99900,
  "currency": "INR",
  "interval": "monthly",
  "current_period_start": "2024-01-15T00:00:00Z",
  "current_period_end": "2024-02-15T00:00:00Z"
}
```

### 7.10 Invoices

```http
POST /v1/invoices
Authorization: Bearer sk_live_...

{
  "customer_id": "cus_01HQXYZ",
  "line_items": [
    {
      "description": "Premium Plan - January 2024",
      "amount": 99900,
      "quantity": 1
    }
  ],
  "due_date": "2024-02-01"
}
```

---

## 8. Webhook Schema

### 8.1 Webhook Event Structure

```json
{
  "id": "evt_01HQXYZ123456789",
  "object": "event",
  "type": "payment_intent.succeeded",
  "api_version": "2024-01-15",
  "created_at": "2024-01-15T10:30:05Z",
  "livemode": true,
  "data": {
    "object": {
      "id": "pi_01HQXYZ123456789",
      "object": "payment_intent",
      "amount": 100000,
      "currency": "INR",
      "status": "succeeded"
    },
    "previous_attributes": {
      "status": "processing"
    }
  }
}
```

### 8.2 Webhook Event Types

| Event | Description |
|-------|-------------|
| `payment_intent.created` | Payment intent was created |
| `payment_intent.processing` | Payment attempt started |
| `payment_intent.requires_action` | Customer action needed |
| `payment_intent.succeeded` | Payment completed |
| `payment_intent.failed` | Payment failed |
| `payment.captured` | Payment captured |
| `payment.updated` | Payment updated (dispute, refund) |
| `refund.created` | Refund initiated |
| `refund.succeeded` | Refund processed |
| `refund.failed` | Refund failed |
| `dispute.created` | Dispute opened |
| `dispute.updated` | Dispute status changed |
| `dispute.closed` | Dispute resolved |
| `settlement.created` | Settlement received |
| `subscription.created` | Subscription started |
| `subscription.renewed` | Subscription renewed |
| `subscription.payment_failed` | Subscription payment failed |
| `subscription.canceled` | Subscription canceled |

---

## 9. SDK Strategy

### 9.1 SDK Principles

- **Idiomatic:** Each SDK follows the conventions of its language
- **Thin:** SDKs are API clients, not business logic containers
- **Generated:** Core HTTP layer auto-generated from OpenAPI spec
- **Typed:** Full type definitions for all request/response objects
- **Documented:** Inline documentation, examples, and guides
- **Tested:** Comprehensive test suites with mock server

### 9.2 JavaScript/TypeScript SDK

```typescript
import { Payos } from '@payos/sdk';

const payos = new Payos({
  secretKey: 'sk_live_...',
  // Optional configuration
  timeout: 30000,
  maxRetries: 3,
  apiVersion: '2024-01-15',
});

// Create payment intent
const intent = await payos.paymentIntents.create({
  amount: 100000,
  currency: 'INR',
  paymentMethodTypes: ['card', 'upi'],
  metadata: { orderId: '12345' },
}, {
  idempotencyKey: 'order_12345_payment',
});

// Confirm payment
const confirmed = await payos.paymentIntents.confirm(intent.id, {
  paymentMethod: {
    type: 'card',
    card: { token: 'tok_123' },
  },
});

// Create refund
const refund = await payos.refunds.create({
  paymentId: 'pay_123',
  amount: 50000,
  reason: 'requested_by_customer',
});

// Webhook verification
const event = payos.webhooks.constructEvent(
  requestBody,
  signature,
  webhookSecret,
);
```

**Client-side (browser):**

```typescript
import { PayosCheckout } from '@payos/checkout-js';

const checkout = new PayosCheckout({
  publishableKey: 'pk_live_...',
});

// Mount payment form
const paymentElement = checkout.createPaymentElement({
  paymentIntentId: 'pi_123',
  appearance: { theme: 'minimal' },
});
paymentElement.mount('#payment-form');
```

### 9.3 Python SDK

```python
import payos

client = payos.Client(secret_key="sk_live_...")

# Create payment intent
intent = client.payment_intents.create(
    amount=100000,
    currency="INR",
    payment_method_types=["card", "upi"],
    metadata={"order_id": "12345"},
    idempotency_key="order_12345_payment",
)

# List payments
payments = client.payments.list(limit=20, status="captured")
for payment in payments.auto_paging_iter():
    print(f"{payment.id}: {payment.amount}")

# Webhook verification
event = payos.Webhook.construct_event(
    payload=request.body,
    signature=request.headers["X-PAYOS-Signature"],
    secret=webhook_secret,
)
```

### 9.4 Go SDK

```go
import "github.com/payos-in/payos-go/v2"

client := payos.NewClient("sk_live_...")

// Create payment intent
intent, err := client.PaymentIntents.Create(&payos.PaymentIntentParams{
    Amount:             payos.Int64(100000),
    Currency:           payos.String("INR"),
    PaymentMethodTypes: []string{"card", "upi"},
    Metadata: map[string]string{
        "order_id": "12345",
    },
    IdempotencyKey: payos.String("order_12345_payment"),
})

// Webhook verification
event, err := payos.VerifyWebhookSignature(payload, signature, secret)
```

### 9.5 Java SDK

```java
import in.payos.Payos;
import in.payos.model.PaymentIntent;

Payos.apiKey = "sk_live_...";

// Create payment intent
PaymentIntentCreateParams params = PaymentIntentCreateParams.builder()
    .setAmount(100000L)
    .setCurrency("INR")
    .addPaymentMethodType("card")
    .addPaymentMethodType("upi")
    .putMetadata("order_id", "12345")
    .build();

PaymentIntent intent = PaymentIntent.create(params,
    RequestOptions.builder()
        .setIdempotencyKey("order_12345_payment")
        .build());
```

### 9.6 PHP SDK

```php
use Payos\PayosClient;

$payos = new PayosClient('sk_live_...');

// Create payment intent
$intent = $payos->paymentIntents->create([
    'amount' => 100000,
    'currency' => 'INR',
    'payment_method_types' => ['card', 'upi'],
    'metadata' => ['order_id' => '12345'],
], [
    'idempotency_key' => 'order_12345_payment',
]);

// Webhook verification
$event = \Payos\Webhook::constructEvent(
    $payload,
    $sigHeader,
    $webhookSecret
);
```

### 9.7 SDK Release and Maintenance

| Aspect | Strategy |
|--------|----------|
| Generation | OpenAPI spec -> openapi-generator for base HTTP layer |
| Customization | Hand-written convenience methods, error handling, retry logic |
| Versioning | Semantic versioning, follows API version |
| Testing | Unit tests with recorded responses, integration tests against sandbox |
| Documentation | Auto-generated API reference + hand-written guides |
| Distribution | npm, PyPI, pkg.go.dev, Maven Central, Packagist |
| Support | GitHub issues, community Discord |

---

## 10. API Testing and Sandbox

### 10.1 Sandbox Environment

- All `test` mode API keys operate against the sandbox
- No real payment processing occurs
- Provider responses are simulated based on test card numbers/UPI IDs
- Webhooks are generated and delivered to merchant endpoints

### 10.2 Test Payment Methods

| Test Value | Simulated Outcome |
|-----------|-------------------|
| Card: 4242424242424242 | Successful payment |
| Card: 4000000000000002 | Card declined |
| Card: 4000000000009995 | Insufficient funds |
| Card: 4000000000003220 | 3DS required |
| UPI: success@upi | Successful UPI payment |
| UPI: failure@upi | UPI payment failed |
| UPI: timeout@upi | UPI timeout |

### 10.3 Webhook Testing

```http
POST /v1/webhook-endpoints/{id}/test
Authorization: Bearer sk_test_...

{
  "event_type": "payment_intent.succeeded"
}

# Sends a test webhook event to the configured endpoint
```
