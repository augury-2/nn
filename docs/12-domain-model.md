# Part XVI: Payment Domain Model

## 1. Overview

The PAYOS domain model represents the complete data structure for payment orchestration, financial operations, and merchant management. Every entity is designed with auditability, immutability of financial records, and multi-tenant isolation as foundational principles.

### Design Principles

1. **Immutability of Financial Records:** Once a payment, refund, or ledger entry reaches a terminal state, it cannot be modified. Corrections are made through new compensating entries.
2. **Audit Trail:** Every state change is recorded with actor, timestamp, reason, and before/after state.
3. **Multi-Tenant Isolation:** All queries are scoped by organization_id. Row-level security enforces isolation at the database layer.
4. **Soft Deletion:** Records are never physically deleted in hot storage. A `deleted_at` timestamp marks logical deletion.
5. **Temporal Awareness:** All timestamps are stored in UTC. Created_at and updated_at are system-managed. Business-meaningful timestamps (authorized_at, captured_at) are explicit fields.
6. **Currency Precision:** All monetary amounts stored as integers in the smallest currency unit (e.g., paisa for INR, cents for USD). No floating-point arithmetic for money.

---

## 2. Entity Definitions

### 2.1 Organization

Represents a top-level business entity (company) that uses PAYOS.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, NOT NULL | Unique identifier (UUIDv7 for time-ordering) |
| name | VARCHAR(255) | NOT NULL | Legal business name |
| display_name | VARCHAR(255) | NOT NULL | Display name in dashboard |
| slug | VARCHAR(63) | UNIQUE, NOT NULL | URL-friendly identifier |
| status | ENUM | NOT NULL | active, suspended, deactivated |
| tier | ENUM | NOT NULL | startup, growth, enterprise |
| country | VARCHAR(2) | NOT NULL | ISO 3166-1 alpha-2 country code |
| currency | VARCHAR(3) | NOT NULL | Default settlement currency (ISO 4217) |
| timezone | VARCHAR(50) | NOT NULL | IANA timezone for reporting |
| settings | JSONB | NOT NULL DEFAULT '{}' | Organization-level configuration |
| metadata | JSONB | NOT NULL DEFAULT '{}' | Custom metadata from merchant |
| created_at | TIMESTAMPTZ | NOT NULL | Record creation timestamp |
| updated_at | TIMESTAMPTZ | NOT NULL | Last modification timestamp |
| deleted_at | TIMESTAMPTZ | NULL | Soft deletion timestamp |

**Indexes:**
- `idx_organizations_slug` UNIQUE on (slug) WHERE deleted_at IS NULL
- `idx_organizations_status` on (status)
- `idx_organizations_created_at` on (created_at)

**Lifecycle:** Created during onboarding. Status transitions: active -> suspended (compliance hold) -> active (resolved) or deactivated (permanent).

**Retention:** Indefinite. Organization records are never purged.

**Mutability:** Name, display_name, settings, metadata are mutable. Slug is immutable after creation. Status changes require audit event.

---

### 2.2 Merchant

Represents a specific merchant account within an organization (an organization may have multiple merchants for different business lines).

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, NOT NULL | Unique identifier |
| organization_id | UUID | FK -> organizations.id, NOT NULL | Parent organization |
| name | VARCHAR(255) | NOT NULL | Merchant name |
| mcc | VARCHAR(4) | NOT NULL | Merchant Category Code |
| status | ENUM | NOT NULL | active, suspended, deactivated |
| risk_level | ENUM | NOT NULL DEFAULT 'standard' | low, standard, elevated, high |
| settlement_schedule | ENUM | NOT NULL DEFAULT 'T+2' | T+0, T+1, T+2, T+3, custom |
| settlement_account | JSONB | NOT NULL | Bank account details (encrypted at rest) |
| webhook_url | TEXT | NULL | Primary webhook endpoint |
| webhook_secret | TEXT | NULL | HMAC secret for webhook signing (encrypted) |
| allowed_currencies | VARCHAR(3)[] | NOT NULL DEFAULT '{INR}' | Currencies this merchant can process |
| allowed_methods | TEXT[] | NOT NULL | Payment methods enabled |
| daily_limit | BIGINT | NULL | Daily transaction volume limit (in paisa) |
| monthly_limit | BIGINT | NULL | Monthly volume limit |
| settings | JSONB | NOT NULL DEFAULT '{}' | Merchant-specific settings |
| metadata | JSONB | NOT NULL DEFAULT '{}' | Custom metadata |
| created_at | TIMESTAMPTZ | NOT NULL | Record creation timestamp |
| updated_at | TIMESTAMPTZ | NOT NULL | Last modification timestamp |
| deleted_at | TIMESTAMPTZ | NULL | Soft deletion timestamp |

**Indexes:**
- `idx_merchants_org_id` on (organization_id)
- `idx_merchants_status` on (status)
- `idx_merchants_mcc` on (mcc)

**Foreign Keys:** organization_id REFERENCES organizations(id)

**Lifecycle:** Created when organization adds a new merchant account. Can be suspended for compliance or deactivated permanently.

**Retention:** Indefinite while organization exists.

**Mutability:** Most fields mutable with audit trail. settlement_account changes require additional verification.

---

### 2.3 User

Represents a human user with access to the PAYOS dashboard.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, NOT NULL | Unique identifier |
| organization_id | UUID | FK -> organizations.id, NOT NULL | Parent organization |
| email | VARCHAR(255) | NOT NULL | Email address (unique per org) |
| name | VARCHAR(255) | NOT NULL | Full name |
| role | ENUM | NOT NULL | owner, admin, developer, analyst, support |
| status | ENUM | NOT NULL | active, invited, suspended, deactivated |
| password_hash | TEXT | NULL | Bcrypt hash (NULL for SSO-only users) |
| mfa_enabled | BOOLEAN | NOT NULL DEFAULT false | Whether MFA is active |
| mfa_secret | TEXT | NULL | TOTP secret (encrypted at rest) |
| last_login_at | TIMESTAMPTZ | NULL | Last successful login |
| login_attempts | INTEGER | NOT NULL DEFAULT 0 | Failed login counter |
| locked_until | TIMESTAMPTZ | NULL | Account lock expiry |
| permissions | JSONB | NOT NULL DEFAULT '{}' | Fine-grained permissions override |
| created_at | TIMESTAMPTZ | NOT NULL | Record creation timestamp |
| updated_at | TIMESTAMPTZ | NOT NULL | Last modification timestamp |
| deleted_at | TIMESTAMPTZ | NULL | Soft deletion timestamp |

**Indexes:**
- `idx_users_org_email` UNIQUE on (organization_id, email) WHERE deleted_at IS NULL
- `idx_users_org_id` on (organization_id)
- `idx_users_status` on (status)

**Uniqueness:** Email must be unique within an organization.

**Lifecycle:** Created via invitation. Transitions: invited -> active (accepted) -> suspended -> active or deactivated.

**Retention:** 7 years after deactivation for audit purposes.

**Mutability:** Email, name, role, permissions are mutable with audit trail. Password changes require current password or reset flow.

---

### 2.4 APIKey

Represents an API credential used for programmatic access.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, NOT NULL | Unique identifier |
| organization_id | UUID | FK -> organizations.id, NOT NULL | Owning organization |
| merchant_id | UUID | FK -> merchants.id, NULL | Scoped to specific merchant (NULL = all) |
| name | VARCHAR(255) | NOT NULL | Human-readable name |
| key_prefix | VARCHAR(12) | NOT NULL | First 12 chars for identification (pk_live_, pk_test_) |
| key_hash | TEXT | NOT NULL | SHA-256 hash of the full key |
| mode | ENUM | NOT NULL | live, test |
| status | ENUM | NOT NULL | active, revoked |
| permissions | TEXT[] | NOT NULL | Granted permissions |
| allowed_ips | INET[] | NULL | IP allowlist (NULL = any) |
| rate_limit | INTEGER | NOT NULL DEFAULT 1000 | Requests per minute |
| last_used_at | TIMESTAMPTZ | NULL | Last API call timestamp |
| expires_at | TIMESTAMPTZ | NULL | Key expiration (NULL = no expiry) |
| revoked_at | TIMESTAMPTZ | NULL | When key was revoked |
| revoked_by | UUID | FK -> users.id, NULL | Who revoked the key |
| created_by | UUID | FK -> users.id, NOT NULL | Who created the key |
| created_at | TIMESTAMPTZ | NOT NULL | Record creation timestamp |
| updated_at | TIMESTAMPTZ | NOT NULL | Last modification timestamp |

**Indexes:**
- `idx_api_keys_key_hash` UNIQUE on (key_hash)
- `idx_api_keys_org_id` on (organization_id)
- `idx_api_keys_prefix` on (key_prefix)
- `idx_api_keys_status` on (status) WHERE status = 'active'

**Security:** The full key is shown only once at creation. Only the hash is stored. The prefix allows identification without exposing the secret.

**Lifecycle:** Created by authorized user. Active until revoked or expired. Cannot be un-revoked (create new key instead).

**Retention:** 7 years (audit requirement).

**Mutability:** name, allowed_ips, rate_limit are mutable. Key itself is immutable. Revocation is a one-way operation.

---

### 2.5 Customer

Represents an end-customer making payments through a merchant.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, NOT NULL | Unique identifier |
| organization_id | UUID | FK -> organizations.id, NOT NULL | Owning organization |
| merchant_id | UUID | FK -> merchants.id, NOT NULL | Associated merchant |
| external_id | VARCHAR(255) | NULL | Merchant's customer ID |
| email | VARCHAR(255) | NULL | Customer email |
| phone | VARCHAR(20) | NULL | Customer phone (E.164 format) |
| name | VARCHAR(255) | NULL | Customer name |
| metadata | JSONB | NOT NULL DEFAULT '{}' | Custom metadata from merchant |
| created_at | TIMESTAMPTZ | NOT NULL | Record creation timestamp |
| updated_at | TIMESTAMPTZ | NOT NULL | Last modification timestamp |
| deleted_at | TIMESTAMPTZ | NULL | Soft deletion timestamp |

**Indexes:**
- `idx_customers_org_merchant` on (organization_id, merchant_id)
- `idx_customers_external_id` UNIQUE on (merchant_id, external_id) WHERE external_id IS NOT NULL AND deleted_at IS NULL
- `idx_customers_email` on (organization_id, email) WHERE email IS NOT NULL

**Lifecycle:** Created on first payment or explicit creation. Soft-deleted on merchant request or data retention expiry.

**Retention:** Per DPDP requirements - retained while active, deleted within 30 days of erasure request.

**Mutability:** All fields mutable. PII fields subject to erasure requests.

---

### 2.6 PaymentMethod

Represents a saved payment method (tokenized card, UPI VPA, bank account).

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, NOT NULL | Unique identifier |
| organization_id | UUID | FK -> organizations.id, NOT NULL | Owning organization |
| customer_id | UUID | FK -> customers.id, NOT NULL | Associated customer |
| type | ENUM | NOT NULL | card, upi, netbanking, wallet, bank_transfer |
| status | ENUM | NOT NULL | active, expired, revoked |
| provider_id | UUID | FK -> providers.id, NOT NULL | Tokenization provider |
| provider_token | TEXT | NOT NULL | Provider's token reference (encrypted) |
| fingerprint | VARCHAR(64) | NOT NULL | Unique fingerprint for deduplication |
| details | JSONB | NOT NULL | Type-specific details (last4, brand, expiry for cards; vpa for UPI) |
| billing_address | JSONB | NULL | Billing address if collected |
| is_default | BOOLEAN | NOT NULL DEFAULT false | Default payment method for customer |
| last_used_at | TIMESTAMPTZ | NULL | Last successful payment |
| created_at | TIMESTAMPTZ | NOT NULL | Record creation timestamp |
| updated_at | TIMESTAMPTZ | NOT NULL | Last modification timestamp |
| deleted_at | TIMESTAMPTZ | NULL | Soft deletion timestamp |

**Indexes:**
- `idx_payment_methods_customer` on (customer_id) WHERE deleted_at IS NULL
- `idx_payment_methods_fingerprint` on (organization_id, fingerprint)
- `idx_payment_methods_provider_token` on (provider_id, provider_token)

**Security:** No raw card numbers stored. Only tokenized references and non-sensitive metadata (last4, brand).

**Lifecycle:** Created during payment with save-for-future. Expired when card expires. Revoked on customer request.

**Retention:** Active methods retained indefinitely. Revoked/expired methods retained 7 years for transaction reference.

**Mutability:** Details (expiry) may be updated by provider. Status transitions are one-way (active -> expired/revoked).

---

### 2.7 PaymentIntent

Represents the merchant's intention to collect a payment. This is the entry point for every payment flow.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, NOT NULL | Unique identifier |
| organization_id | UUID | FK -> organizations.id, NOT NULL | Owning organization |
| merchant_id | UUID | FK -> merchants.id, NOT NULL | Associated merchant |
| customer_id | UUID | FK -> customers.id, NULL | Associated customer |
| idempotency_key | VARCHAR(255) | NOT NULL | Client-provided idempotency key |
| amount | BIGINT | NOT NULL, CHECK > 0 | Amount in smallest currency unit |
| currency | VARCHAR(3) | NOT NULL | ISO 4217 currency code |
| status | ENUM | NOT NULL | created, processing, requires_action, succeeded, failed, canceled |
| description | TEXT | NULL | Payment description |
| statement_descriptor | VARCHAR(22) | NULL | Statement descriptor for cardholder |
| payment_method_types | TEXT[] | NOT NULL | Allowed payment method types |
| capture_method | ENUM | NOT NULL DEFAULT 'automatic' | automatic, manual |
| confirmation_method | ENUM | NOT NULL DEFAULT 'automatic' | automatic, manual |
| setup_future_usage | ENUM | NULL | off_session, on_session |
| return_url | TEXT | NULL | URL for redirect-based methods |
| order_id | VARCHAR(255) | NULL | Merchant's order reference |
| receipt_email | VARCHAR(255) | NULL | Email for payment receipt |
| shipping | JSONB | NULL | Shipping details |
| metadata | JSONB | NOT NULL DEFAULT '{}' | Custom metadata |
| last_payment_error | JSONB | NULL | Details of last failed attempt |
| canceled_at | TIMESTAMPTZ | NULL | When intent was canceled |
| cancellation_reason | ENUM | NULL | duplicate, fraudulent, requested_by_customer, abandoned |
| expires_at | TIMESTAMPTZ | NOT NULL | Intent expiration (default: created_at + 24h) |
| created_at | TIMESTAMPTZ | NOT NULL | Record creation timestamp |
| updated_at | TIMESTAMPTZ | NOT NULL | Last modification timestamp |

**Indexes:**
- `idx_payment_intents_idempotency` UNIQUE on (merchant_id, idempotency_key)
- `idx_payment_intents_org_merchant` on (organization_id, merchant_id)
- `idx_payment_intents_status` on (status) WHERE status NOT IN ('succeeded', 'failed', 'canceled')
- `idx_payment_intents_customer` on (customer_id) WHERE customer_id IS NOT NULL
- `idx_payment_intents_order_id` on (merchant_id, order_id) WHERE order_id IS NOT NULL
- `idx_payment_intents_created_at` on (created_at)
- `idx_payment_intents_expires_at` on (expires_at) WHERE status = 'created'

**Partitioning:** Range partitioned by created_at (monthly partitions).

**Lifecycle:**
- Created: Initial state, awaiting payment method or confirmation
- Processing: Payment attempt in progress
- Requires Action: Customer action needed (3DS, redirect)
- Succeeded: Payment completed successfully
- Failed: All attempts exhausted, terminal failure
- Canceled: Merchant or system canceled

**Retention:** 10 years (financial record requirement).

**Mutability:** Mutable while in 'created' status (amount, metadata, etc.). Immutable after first attempt begins. Status transitions follow state machine rules.

---

### 2.8 PaymentAttempt

Represents a single attempt to process a payment through a specific provider.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, NOT NULL | Unique identifier |
| organization_id | UUID | FK -> organizations.id, NOT NULL | Owning organization |
| payment_intent_id | UUID | FK -> payment_intents.id, NOT NULL | Parent payment intent |
| attempt_number | SMALLINT | NOT NULL | Sequential attempt number (1, 2, 3...) |
| provider_id | UUID | FK -> providers.id, NOT NULL | Selected provider |
| provider_account_id | UUID | FK -> provider_accounts.id, NOT NULL | Provider account used |
| routing_decision_id | UUID | FK -> routing_decisions.id, NOT NULL | Routing decision reference |
| status | ENUM | NOT NULL | processing, authorized, captured, failed, canceled |
| amount | BIGINT | NOT NULL | Amount attempted |
| currency | VARCHAR(3) | NOT NULL | Currency |
| payment_method_type | ENUM | NOT NULL | Method type used |
| payment_method_id | UUID | FK -> payment_methods.id, NULL | Saved payment method (if used) |
| payment_method_details | JSONB | NOT NULL | Payment method snapshot |
| provider_reference | VARCHAR(255) | NULL | Provider's transaction ID |
| provider_response | JSONB | NULL | Raw provider response (sanitized) |
| failure_code | VARCHAR(50) | NULL | Normalized failure code |
| failure_message | TEXT | NULL | Human-readable failure message |
| failure_category | ENUM | NULL | hard_decline, soft_decline, timeout, error, fraud |
| is_retryable | BOOLEAN | NULL | Whether failure is eligible for retry |
| three_ds_status | ENUM | NULL | not_required, required, completed, failed |
| three_ds_version | VARCHAR(5) | NULL | 3DS version used |
| risk_score | DECIMAL(5,4) | NULL | Risk score at time of attempt |
| latency_ms | INTEGER | NULL | Total provider call duration |
| started_at | TIMESTAMPTZ | NOT NULL | When attempt began |
| completed_at | TIMESTAMPTZ | NULL | When attempt finished |
| created_at | TIMESTAMPTZ | NOT NULL | Record creation timestamp |
| updated_at | TIMESTAMPTZ | NOT NULL | Last modification timestamp |

**Indexes:**
- `idx_payment_attempts_intent` on (payment_intent_id, attempt_number)
- `idx_payment_attempts_provider_ref` on (provider_id, provider_reference) WHERE provider_reference IS NOT NULL
- `idx_payment_attempts_org_status` on (organization_id, status)
- `idx_payment_attempts_provider_status` on (provider_id, status, created_at)
- `idx_payment_attempts_created_at` on (created_at)

**Partitioning:** Range partitioned by created_at (monthly).

**Uniqueness:** (payment_intent_id, attempt_number) is unique.

**Lifecycle:** Created when routing decision is made. Transitions: processing -> authorized -> captured, or processing -> failed.

**Retention:** 10 years.

**Mutability:** Only status and completion fields change after creation. Provider response captured once. Never modified after terminal state.

---

### 2.9 Payment

Represents a successfully completed payment (the terminal successful state).

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, NOT NULL | Unique identifier |
| organization_id | UUID | FK -> organizations.id, NOT NULL | Owning organization |
| merchant_id | UUID | FK -> merchants.id, NOT NULL | Associated merchant |
| payment_intent_id | UUID | FK -> payment_intents.id, NOT NULL | Source intent |
| payment_attempt_id | UUID | FK -> payment_attempts.id, NOT NULL | Successful attempt |
| customer_id | UUID | FK -> customers.id, NULL | Customer |
| amount | BIGINT | NOT NULL | Captured amount |
| currency | VARCHAR(3) | NOT NULL | Currency |
| net_amount | BIGINT | NOT NULL | Amount after fees |
| fee_amount | BIGINT | NOT NULL | Platform + provider fees |
| provider_fee | BIGINT | NOT NULL | Provider's fee |
| platform_fee | BIGINT | NOT NULL | PAYOS platform fee |
| status | ENUM | NOT NULL | captured, partially_refunded, refunded, disputed |
| payment_method_type | ENUM | NOT NULL | Payment method type |
| payment_method_details | JSONB | NOT NULL | Method details snapshot |
| provider_id | UUID | FK -> providers.id, NOT NULL | Provider that processed |
| provider_reference | VARCHAR(255) | NOT NULL | Provider's payment ID |
| description | TEXT | NULL | Payment description |
| statement_descriptor | VARCHAR(22) | NULL | Statement descriptor |
| receipt_url | TEXT | NULL | Receipt URL |
| refunded_amount | BIGINT | NOT NULL DEFAULT 0 | Total refunded |
| disputed_amount | BIGINT | NOT NULL DEFAULT 0 | Total disputed |
| metadata | JSONB | NOT NULL DEFAULT '{}' | Custom metadata |
| captured_at | TIMESTAMPTZ | NOT NULL | Capture timestamp |
| created_at | TIMESTAMPTZ | NOT NULL | Record creation timestamp |
| updated_at | TIMESTAMPTZ | NOT NULL | Last modification timestamp |

**Indexes:**
- `idx_payments_org_merchant` on (organization_id, merchant_id)
- `idx_payments_intent` UNIQUE on (payment_intent_id)
- `idx_payments_provider_ref` on (provider_id, provider_reference)
- `idx_payments_customer` on (customer_id) WHERE customer_id IS NOT NULL
- `idx_payments_status` on (status)
- `idx_payments_captured_at` on (captured_at)
- `idx_payments_created_at` on (created_at)

**Partitioning:** Range partitioned by created_at (monthly).

**Lifecycle:** Created upon successful capture. Status may change to partially_refunded, refunded, or disputed.

**Retention:** 10 years.

**Mutability:** Status, refunded_amount, disputed_amount may change. Amount, fee calculations, and provider details are immutable.

---

### 2.10 Refund

Represents a refund (full or partial) against a payment.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, NOT NULL | Unique identifier |
| organization_id | UUID | FK -> organizations.id, NOT NULL | Owning organization |
| payment_id | UUID | FK -> payments.id, NOT NULL | Parent payment |
| idempotency_key | VARCHAR(255) | NOT NULL | Idempotency key |
| amount | BIGINT | NOT NULL, CHECK > 0 | Refund amount |
| currency | VARCHAR(3) | NOT NULL | Currency |
| status | ENUM | NOT NULL | pending, processing, succeeded, failed |
| reason | ENUM | NULL | duplicate, fraudulent, requested_by_customer, other |
| description | TEXT | NULL | Refund reason description |
| provider_id | UUID | FK -> providers.id, NOT NULL | Provider processing refund |
| provider_reference | VARCHAR(255) | NULL | Provider's refund ID |
| provider_response | JSONB | NULL | Provider response |
| failure_reason | TEXT | NULL | Failure description |
| initiated_by | UUID | FK -> users.id, NULL | User who initiated (NULL for API) |
| approved_by | UUID | FK -> users.id, NULL | User who approved (if approval required) |
| metadata | JSONB | NOT NULL DEFAULT '{}' | Custom metadata |
| created_at | TIMESTAMPTZ | NOT NULL | Record creation timestamp |
| updated_at | TIMESTAMPTZ | NOT NULL | Last modification timestamp |

**Indexes:**
- `idx_refunds_payment` on (payment_id)
- `idx_refunds_idempotency` UNIQUE on (payment_id, idempotency_key)
- `idx_refunds_org_status` on (organization_id, status)
- `idx_refunds_provider_ref` on (provider_id, provider_reference)
- `idx_refunds_created_at` on (created_at)

**Constraints:**
- Sum of all successful refunds for a payment must not exceed payment.amount
- CHECK: amount > 0 AND amount <= (SELECT amount - refunded_amount FROM payments WHERE id = payment_id) -- enforced in application

**Lifecycle:** pending -> processing -> succeeded/failed. Failed refunds can be retried (new refund record).

**Retention:** 10 years.

**Mutability:** Only status and provider response fields change after creation.

---

### 2.11 Dispute

Represents a chargeback or dispute raised against a payment.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, NOT NULL | Unique identifier |
| organization_id | UUID | FK -> organizations.id, NOT NULL | Owning organization |
| payment_id | UUID | FK -> payments.id, NOT NULL | Disputed payment |
| provider_id | UUID | FK -> providers.id, NOT NULL | Provider managing dispute |
| provider_dispute_id | VARCHAR(255) | NOT NULL | Provider's dispute reference |
| amount | BIGINT | NOT NULL | Disputed amount |
| currency | VARCHAR(3) | NOT NULL | Currency |
| status | ENUM | NOT NULL | needs_response, under_review, won, lost, accepted |
| reason | ENUM | NOT NULL | fraudulent, unrecognized, duplicate, product_not_received, product_unacceptable, subscription_canceled, other |
| evidence | JSONB | NULL | Submitted evidence |
| evidence_due_by | TIMESTAMPTZ | NULL | Evidence submission deadline |
| provider_response | JSONB | NULL | Provider updates |
| resolved_at | TIMESTAMPTZ | NULL | Resolution timestamp |
| metadata | JSONB | NOT NULL DEFAULT '{}' | Custom metadata |
| created_at | TIMESTAMPTZ | NOT NULL | Record creation timestamp |
| updated_at | TIMESTAMPTZ | NOT NULL | Last modification timestamp |

**Indexes:**
- `idx_disputes_payment` on (payment_id)
- `idx_disputes_org_status` on (organization_id, status)
- `idx_disputes_provider` on (provider_id, provider_dispute_id)
- `idx_disputes_evidence_due` on (evidence_due_by) WHERE status = 'needs_response'
- `idx_disputes_created_at` on (created_at)

**Lifecycle:** Created from provider webhook. Transitions: needs_response -> under_review -> won/lost, or needs_response -> accepted.

**Retention:** 10 years.

**Mutability:** Status, evidence, and resolution fields change. Amount and reason are set at creation and immutable.

---

### 2.12 Provider

Represents a payment service provider integrated with PAYOS.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, NOT NULL | Unique identifier |
| code | VARCHAR(50) | UNIQUE, NOT NULL | Provider code (razorpay, cashfree, stripe, etc.) |
| name | VARCHAR(255) | NOT NULL | Display name |
| status | ENUM | NOT NULL | active, degraded, disabled, maintenance |
| type | ENUM | NOT NULL | payment_gateway, acquirer, aggregator, wallet |
| supported_methods | TEXT[] | NOT NULL | Supported payment method types |
| supported_currencies | VARCHAR(3)[] | NOT NULL | Supported currencies |
| supported_countries | VARCHAR(2)[] | NOT NULL | Supported countries |
| capabilities | JSONB | NOT NULL | Feature capabilities (3ds, recurring, refunds, etc.) |
| api_version | VARCHAR(20) | NOT NULL | Current API version in use |
| base_url | TEXT | NOT NULL | API base URL |
| webhook_endpoint | TEXT | NOT NULL | Our webhook endpoint for this provider |
| health_check_url | TEXT | NULL | Health check endpoint |
| timeout_ms | INTEGER | NOT NULL DEFAULT 30000 | API call timeout |
| retry_config | JSONB | NOT NULL | Retry configuration |
| rate_limits | JSONB | NOT NULL | Provider rate limit configuration |
| documentation_url | TEXT | NULL | Provider documentation link |
| settings | JSONB | NOT NULL DEFAULT '{}' | Provider-wide settings |
| created_at | TIMESTAMPTZ | NOT NULL | Record creation timestamp |
| updated_at | TIMESTAMPTZ | NOT NULL | Last modification timestamp |

**Indexes:**
- `idx_providers_code` UNIQUE on (code)
- `idx_providers_status` on (status)
- `idx_providers_type` on (type)

**Lifecycle:** Created during platform setup. Status reflects current health. Disabled providers receive no traffic.

**Retention:** Indefinite.

**Mutability:** All configuration fields mutable by platform administrators. Code is immutable.

---

### 2.13 ProviderAccount

Represents a merchant's account/credentials with a specific provider.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, NOT NULL | Unique identifier |
| organization_id | UUID | FK -> organizations.id, NOT NULL | Owning organization |
| merchant_id | UUID | FK -> merchants.id, NOT NULL | Associated merchant |
| provider_id | UUID | FK -> providers.id, NOT NULL | Provider |
| status | ENUM | NOT NULL | active, suspended, disconnected |
| credentials | JSONB | NOT NULL | Encrypted provider credentials |
| mode | ENUM | NOT NULL | live, test |
| label | VARCHAR(255) | NULL | Human-readable label |
| priority | INTEGER | NOT NULL DEFAULT 0 | Default priority for routing |
| supported_methods | TEXT[] | NOT NULL | Methods enabled on this account |
| daily_limit | BIGINT | NULL | Daily volume limit |
| monthly_limit | BIGINT | NULL | Monthly volume limit |
| min_amount | BIGINT | NULL | Minimum transaction amount |
| max_amount | BIGINT | NULL | Maximum transaction amount |
| fee_structure | JSONB | NOT NULL | Fee configuration for this account |
| settings | JSONB | NOT NULL DEFAULT '{}' | Account-specific settings |
| connected_at | TIMESTAMPTZ | NOT NULL | When account was connected |
| last_transaction_at | TIMESTAMPTZ | NULL | Last successful transaction |
| created_at | TIMESTAMPTZ | NOT NULL | Record creation timestamp |
| updated_at | TIMESTAMPTZ | NOT NULL | Last modification timestamp |

**Indexes:**
- `idx_provider_accounts_org_merchant` on (organization_id, merchant_id)
- `idx_provider_accounts_provider` on (provider_id)
- `idx_provider_accounts_status` on (status) WHERE status = 'active'

**Security:** credentials field is encrypted at rest using envelope encryption (AWS KMS). Decrypted only in provider adapter memory during API calls.

**Lifecycle:** Connected during merchant onboarding. Suspended if credentials expire. Disconnected on merchant request.

**Retention:** Indefinite while merchant is active. Credentials purged 90 days after disconnection.

**Mutability:** Credentials, limits, fee structure, settings are mutable. Provider_id is immutable.

---

### 2.14 ProviderTransaction

Represents a record of interaction with a provider's API (for reconciliation and audit).

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, NOT NULL | Unique identifier |
| organization_id | UUID | FK -> organizations.id, NOT NULL | Owning organization |
| payment_attempt_id | UUID | FK -> payment_attempts.id, NULL | Associated attempt |
| refund_id | UUID | FK -> refunds.id, NULL | Associated refund |
| provider_id | UUID | FK -> providers.id, NOT NULL | Provider |
| provider_account_id | UUID | FK -> provider_accounts.id, NOT NULL | Provider account |
| type | ENUM | NOT NULL | authorization, capture, refund, void, inquiry |
| direction | ENUM | NOT NULL | outbound (us to provider), inbound (webhook from provider) |
| provider_reference | VARCHAR(255) | NULL | Provider's reference ID |
| request_payload | JSONB | NULL | Sanitized request (no secrets) |
| response_payload | JSONB | NULL | Provider response |
| response_code | VARCHAR(50) | NULL | Provider response code |
| http_status | SMALLINT | NULL | HTTP status code |
| latency_ms | INTEGER | NULL | Call duration |
| error | TEXT | NULL | Error message if failed |
| idempotency_key | VARCHAR(255) | NULL | Idempotency key sent to provider |
| created_at | TIMESTAMPTZ | NOT NULL | Record creation timestamp |

**Indexes:**
- `idx_provider_txns_attempt` on (payment_attempt_id)
- `idx_provider_txns_refund` on (refund_id)
- `idx_provider_txns_provider_ref` on (provider_id, provider_reference)
- `idx_provider_txns_created_at` on (created_at)

**Partitioning:** Range partitioned by created_at (monthly).

**Lifecycle:** Created for every provider API interaction. Immutable after creation.

**Retention:** 7 years.

**Mutability:** Completely immutable. Write-once record.

---

### 2.15 RoutingRule

Represents a routing configuration rule for traffic distribution.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, NOT NULL | Unique identifier |
| organization_id | UUID | FK -> organizations.id, NOT NULL | Owning organization |
| merchant_id | UUID | FK -> merchants.id, NULL | Scoped to merchant (NULL = org-wide) |
| name | VARCHAR(255) | NOT NULL | Rule name |
| description | TEXT | NULL | Rule description |
| priority | INTEGER | NOT NULL | Rule evaluation order (lower = higher priority) |
| status | ENUM | NOT NULL | active, inactive, draft |
| strategy | ENUM | NOT NULL | priority, weighted, cost_optimized, success_optimized, latency_optimized, dynamic |
| conditions | JSONB | NOT NULL | Matching conditions (amount range, currency, method, time, etc.) |
| provider_config | JSONB | NOT NULL | Provider weights/priorities for this rule |
| fallback_config | JSONB | NULL | Fallback providers if primary fails |
| effective_from | TIMESTAMPTZ | NULL | Rule activation time |
| effective_until | TIMESTAMPTZ | NULL | Rule deactivation time |
| version | INTEGER | NOT NULL DEFAULT 1 | Version number for optimistic locking |
| created_by | UUID | FK -> users.id, NOT NULL | Creator |
| created_at | TIMESTAMPTZ | NOT NULL | Record creation timestamp |
| updated_at | TIMESTAMPTZ | NOT NULL | Last modification timestamp |

**Indexes:**
- `idx_routing_rules_org_merchant` on (organization_id, merchant_id)
- `idx_routing_rules_status_priority` on (status, priority) WHERE status = 'active'
- `idx_routing_rules_effective` on (effective_from, effective_until)

**Lifecycle:** Created in draft, activated, can be deactivated. Version incremented on each change.

**Retention:** Indefinite (rules history is valuable for routing analysis).

**Mutability:** All fields mutable while in draft. Active rules require version increment. Deactivated rules are immutable.

---

### 2.16 RoutingDecision

Records every routing decision made by the routing engine (immutable audit record).

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, NOT NULL | Unique identifier |
| organization_id | UUID | FK -> organizations.id, NOT NULL | Owning organization |
| payment_intent_id | UUID | FK -> payment_intents.id, NOT NULL | Payment intent |
| payment_attempt_id | UUID | FK -> payment_attempts.id, NOT NULL | Resulting attempt |
| routing_rule_id | UUID | FK -> routing_rules.id, NULL | Rule that matched |
| strategy_used | ENUM | NOT NULL | Strategy that produced decision |
| provider_selected | UUID | FK -> providers.id, NOT NULL | Selected provider |
| provider_account_selected | UUID | FK -> provider_accounts.id, NOT NULL | Selected account |
| candidates | JSONB | NOT NULL | All candidates considered with scores |
| scores | JSONB | NOT NULL | Scoring breakdown (success_prob, cost, latency) |
| factors | JSONB | NOT NULL | Factors that influenced decision |
| is_retry | BOOLEAN | NOT NULL DEFAULT false | Whether this is a retry routing |
| previous_providers | UUID[] | NULL | Providers already tried |
| decision_latency_us | INTEGER | NOT NULL | Decision time in microseconds |
| created_at | TIMESTAMPTZ | NOT NULL | Record creation timestamp |

**Indexes:**
- `idx_routing_decisions_intent` on (payment_intent_id)
- `idx_routing_decisions_attempt` on (payment_attempt_id)
- `idx_routing_decisions_provider` on (provider_selected, created_at)
- `idx_routing_decisions_created_at` on (created_at)

**Partitioning:** Range partitioned by created_at (monthly).

**Lifecycle:** Created once per routing decision. Immutable.

**Retention:** 3 years (analytics and routing optimization).

**Mutability:** Completely immutable. Write-once audit record.

---

### 2.17 WebhookEvent

Records inbound webhook events from payment providers.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, NOT NULL | Unique identifier |
| organization_id | UUID | FK -> organizations.id, NOT NULL | Target organization |
| provider_id | UUID | FK -> providers.id, NOT NULL | Source provider |
| provider_event_id | VARCHAR(255) | NOT NULL | Provider's event ID |
| event_type | VARCHAR(100) | NOT NULL | Event type (payment.captured, refund.processed, etc.) |
| payload | JSONB | NOT NULL | Full webhook payload |
| headers | JSONB | NOT NULL | Relevant HTTP headers |
| signature_valid | BOOLEAN | NOT NULL | Signature verification result |
| status | ENUM | NOT NULL | received, processing, processed, failed, duplicate |
| processing_result | JSONB | NULL | Processing outcome |
| error | TEXT | NULL | Error if processing failed |
| received_at | TIMESTAMPTZ | NOT NULL | When webhook was received |
| processed_at | TIMESTAMPTZ | NULL | When processing completed |
| created_at | TIMESTAMPTZ | NOT NULL | Record creation timestamp |

**Indexes:**
- `idx_webhook_events_provider_event` UNIQUE on (provider_id, provider_event_id)
- `idx_webhook_events_org` on (organization_id)
- `idx_webhook_events_status` on (status) WHERE status NOT IN ('processed', 'duplicate')
- `idx_webhook_events_type` on (event_type, created_at)
- `idx_webhook_events_received_at` on (received_at)

**Deduplication:** (provider_id, provider_event_id) uniqueness prevents processing duplicate webhooks.

**Lifecycle:** received -> processing -> processed/failed/duplicate. Failed events can be retried.

**Retention:** 2 years.

**Mutability:** Status and processing_result fields update. Payload and headers are immutable.

---

### 2.18 EventLog

General-purpose event log for outbound events (webhooks to merchants).

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, NOT NULL | Unique identifier |
| organization_id | UUID | FK -> organizations.id, NOT NULL | Target organization |
| merchant_id | UUID | FK -> merchants.id, NOT NULL | Target merchant |
| event_type | VARCHAR(100) | NOT NULL | Event type |
| resource_type | VARCHAR(50) | NOT NULL | Resource type (payment, refund, dispute) |
| resource_id | UUID | NOT NULL | Resource identifier |
| payload | JSONB | NOT NULL | Event payload sent to merchant |
| webhook_url | TEXT | NOT NULL | Delivery endpoint |
| status | ENUM | NOT NULL | pending, delivered, failed, exhausted |
| attempts | SMALLINT | NOT NULL DEFAULT 0 | Delivery attempt count |
| last_attempt_at | TIMESTAMPTZ | NULL | Last delivery attempt |
| last_response_code | SMALLINT | NULL | Last HTTP response code |
| last_error | TEXT | NULL | Last error message |
| next_retry_at | TIMESTAMPTZ | NULL | Next retry scheduled time |
| delivered_at | TIMESTAMPTZ | NULL | Successful delivery time |
| created_at | TIMESTAMPTZ | NOT NULL | Record creation timestamp |
| updated_at | TIMESTAMPTZ | NOT NULL | Last modification timestamp |

**Indexes:**
- `idx_event_logs_org_merchant` on (organization_id, merchant_id)
- `idx_event_logs_resource` on (resource_type, resource_id)
- `idx_event_logs_status` on (status) WHERE status IN ('pending', 'failed')
- `idx_event_logs_next_retry` on (next_retry_at) WHERE status = 'failed'
- `idx_event_logs_created_at` on (created_at)

**Lifecycle:** Created when event occurs. Retried up to configured max (default 8). Exhausted after all retries fail.

**Retention:** 90 days for delivery records, 7 years for payload (audit).

**Mutability:** Status, attempts, response fields update with each delivery attempt.

---

### 2.19 Invoice

Represents a billing invoice for a merchant (PAYOS platform fees).

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, NOT NULL | Unique identifier |
| organization_id | UUID | FK -> organizations.id, NOT NULL | Billed organization |
| merchant_id | UUID | FK -> merchants.id, NOT NULL | Billed merchant |
| invoice_number | VARCHAR(50) | UNIQUE, NOT NULL | Sequential invoice number |
| period_start | DATE | NOT NULL | Billing period start |
| period_end | DATE | NOT NULL | Billing period end |
| status | ENUM | NOT NULL | draft, finalized, paid, overdue, void |
| currency | VARCHAR(3) | NOT NULL | Invoice currency |
| subtotal | BIGINT | NOT NULL | Total before tax |
| tax_amount | BIGINT | NOT NULL DEFAULT 0 | Tax (GST) |
| total | BIGINT | NOT NULL | Total due |
| paid_amount | BIGINT | NOT NULL DEFAULT 0 | Amount paid |
| line_items | JSONB | NOT NULL | Itemized charges |
| due_date | DATE | NOT NULL | Payment due date |
| paid_at | TIMESTAMPTZ | NULL | Payment timestamp |
| notes | TEXT | NULL | Invoice notes |
| pdf_url | TEXT | NULL | Generated PDF URL |
| created_at | TIMESTAMPTZ | NOT NULL | Record creation timestamp |
| updated_at | TIMESTAMPTZ | NOT NULL | Last modification timestamp |

**Indexes:**
- `idx_invoices_org_merchant` on (organization_id, merchant_id)
- `idx_invoices_number` UNIQUE on (invoice_number)
- `idx_invoices_status` on (status)
- `idx_invoices_due_date` on (due_date) WHERE status IN ('finalized', 'overdue')

**Lifecycle:** draft -> finalized -> paid/overdue -> paid/void.

**Retention:** 10 years (financial record).

**Mutability:** Draft invoices are fully mutable. Finalized invoices are immutable (void and re-issue if correction needed).

---

### 2.20 Subscription

Represents a recurring payment subscription managed through PAYOS.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, NOT NULL | Unique identifier |
| organization_id | UUID | FK -> organizations.id, NOT NULL | Owning organization |
| merchant_id | UUID | FK -> merchants.id, NOT NULL | Associated merchant |
| customer_id | UUID | FK -> customers.id, NOT NULL | Subscriber |
| payment_method_id | UUID | FK -> payment_methods.id, NULL | Saved payment method |
| plan_id | VARCHAR(255) | NOT NULL | Merchant's plan identifier |
| status | ENUM | NOT NULL | active, paused, past_due, canceled, expired |
| amount | BIGINT | NOT NULL | Recurring amount |
| currency | VARCHAR(3) | NOT NULL | Currency |
| interval | ENUM | NOT NULL | daily, weekly, monthly, quarterly, yearly |
| interval_count | SMALLINT | NOT NULL DEFAULT 1 | Number of intervals between billings |
| current_period_start | TIMESTAMPTZ | NOT NULL | Current billing period start |
| current_period_end | TIMESTAMPTZ | NOT NULL | Current billing period end |
| trial_end | TIMESTAMPTZ | NULL | Trial period end |
| cancel_at_period_end | BOOLEAN | NOT NULL DEFAULT false | Cancel at end of current period |
| canceled_at | TIMESTAMPTZ | NULL | Cancellation timestamp |
| cancellation_reason | TEXT | NULL | Reason for cancellation |
| retry_count | SMALLINT | NOT NULL DEFAULT 0 | Payment retry attempts this period |
| max_retries | SMALLINT | NOT NULL DEFAULT 3 | Max retries before past_due |
| metadata | JSONB | NOT NULL DEFAULT '{}' | Custom metadata |
| created_at | TIMESTAMPTZ | NOT NULL | Record creation timestamp |
| updated_at | TIMESTAMPTZ | NOT NULL | Last modification timestamp |

**Indexes:**
- `idx_subscriptions_org_merchant` on (organization_id, merchant_id)
- `idx_subscriptions_customer` on (customer_id)
- `idx_subscriptions_status` on (status) WHERE status IN ('active', 'past_due')
- `idx_subscriptions_period_end` on (current_period_end) WHERE status = 'active'

**Lifecycle:** active -> past_due (payment failed) -> active (retry succeeded) or canceled. Active -> paused -> active. Active -> expired (term ended).

**Retention:** 7 years after cancellation.

**Mutability:** Amount, interval, payment method are mutable (effective next period). Historical periods are immutable.

---

### 2.21 Settlement

Represents a settlement batch from a provider (money received).

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, NOT NULL | Unique identifier |
| organization_id | UUID | FK -> organizations.id, NOT NULL | Owning organization |
| merchant_id | UUID | FK -> merchants.id, NOT NULL | Merchant |
| provider_id | UUID | FK -> providers.id, NOT NULL | Settling provider |
| provider_account_id | UUID | FK -> provider_accounts.id, NOT NULL | Provider account |
| provider_settlement_id | VARCHAR(255) | NOT NULL | Provider's settlement reference |
| status | ENUM | NOT NULL | pending, confirmed, reconciled, disputed, adjusted |
| currency | VARCHAR(3) | NOT NULL | Settlement currency |
| gross_amount | BIGINT | NOT NULL | Gross settlement amount |
| fee_amount | BIGINT | NOT NULL | Provider fees deducted |
| tax_amount | BIGINT | NOT NULL DEFAULT 0 | Tax on fees |
| net_amount | BIGINT | NOT NULL | Net amount received |
| adjustment_amount | BIGINT | NOT NULL DEFAULT 0 | Adjustments (chargebacks, corrections) |
| transaction_count | INTEGER | NOT NULL | Number of transactions in settlement |
| settlement_date | DATE | NOT NULL | Settlement value date |
| period_start | TIMESTAMPTZ | NOT NULL | Settlement period start |
| period_end | TIMESTAMPTZ | NOT NULL | Settlement period end |
| bank_reference | VARCHAR(255) | NULL | Bank transfer reference |
| reconciliation_status | ENUM | NOT NULL DEFAULT 'pending' | pending, matched, partial_match, mismatch |
| notes | TEXT | NULL | Settlement notes |
| raw_file_url | TEXT | NULL | Raw settlement file from provider |
| created_at | TIMESTAMPTZ | NOT NULL | Record creation timestamp |
| updated_at | TIMESTAMPTZ | NOT NULL | Last modification timestamp |

**Indexes:**
- `idx_settlements_org_merchant` on (organization_id, merchant_id)
- `idx_settlements_provider` on (provider_id, provider_settlement_id)
- `idx_settlements_status` on (status)
- `idx_settlements_date` on (settlement_date)
- `idx_settlements_recon_status` on (reconciliation_status) WHERE reconciliation_status != 'matched'

**Lifecycle:** pending (received from provider) -> confirmed (verified) -> reconciled (matched with transactions).

**Retention:** 10 years.

**Mutability:** Status and reconciliation fields change. Financial amounts are immutable after confirmation.

---

### 2.22 SettlementLine

Individual transaction within a settlement batch.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, NOT NULL | Unique identifier |
| settlement_id | UUID | FK -> settlements.id, NOT NULL | Parent settlement |
| organization_id | UUID | FK -> organizations.id, NOT NULL | Owning organization |
| payment_id | UUID | FK -> payments.id, NULL | Matched payment |
| refund_id | UUID | FK -> refunds.id, NULL | Matched refund |
| type | ENUM | NOT NULL | payment, refund, chargeback, fee, adjustment |
| provider_reference | VARCHAR(255) | NOT NULL | Provider's transaction reference |
| amount | BIGINT | NOT NULL | Line amount |
| fee | BIGINT | NOT NULL DEFAULT 0 | Fee for this line |
| net_amount | BIGINT | NOT NULL | Net amount |
| currency | VARCHAR(3) | NOT NULL | Currency |
| transaction_date | TIMESTAMPTZ | NOT NULL | Original transaction date |
| match_status | ENUM | NOT NULL DEFAULT 'pending' | pending, matched, unmatched, disputed |
| match_details | JSONB | NULL | Matching details and discrepancies |
| created_at | TIMESTAMPTZ | NOT NULL | Record creation timestamp |

**Indexes:**
- `idx_settlement_lines_settlement` on (settlement_id)
- `idx_settlement_lines_payment` on (payment_id) WHERE payment_id IS NOT NULL
- `idx_settlement_lines_refund` on (refund_id) WHERE refund_id IS NOT NULL
- `idx_settlement_lines_provider_ref` on (provider_reference)
- `idx_settlement_lines_match_status` on (match_status) WHERE match_status != 'matched'

**Lifecycle:** Created during settlement import. Match status updated during reconciliation.

**Retention:** Same as parent settlement (10 years).

**Mutability:** match_status and match_details update during reconciliation. Financial fields are immutable.

---

### 2.23 ReconciliationRecord

Tracks reconciliation runs and their results.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, NOT NULL | Unique identifier |
| organization_id | UUID | FK -> organizations.id, NOT NULL | Owning organization |
| merchant_id | UUID | FK -> merchants.id, NOT NULL | Merchant |
| provider_id | UUID | FK -> providers.id, NOT NULL | Provider |
| settlement_id | UUID | FK -> settlements.id, NULL | Settlement being reconciled |
| type | ENUM | NOT NULL | settlement, daily_balance, transaction_level |
| status | ENUM | NOT NULL | running, completed, failed, requires_review |
| period_start | TIMESTAMPTZ | NOT NULL | Reconciliation period start |
| period_end | TIMESTAMPTZ | NOT NULL | Reconciliation period end |
| total_records | INTEGER | NOT NULL DEFAULT 0 | Total records processed |
| matched_count | INTEGER | NOT NULL DEFAULT 0 | Successfully matched |
| unmatched_count | INTEGER | NOT NULL DEFAULT 0 | Unmatched records |
| discrepancy_count | INTEGER | NOT NULL DEFAULT 0 | Amount discrepancies |
| total_discrepancy_amount | BIGINT | NOT NULL DEFAULT 0 | Total discrepancy amount |
| currency | VARCHAR(3) | NOT NULL | Currency |
| details | JSONB | NOT NULL DEFAULT '{}' | Detailed results |
| started_at | TIMESTAMPTZ | NOT NULL | Run start time |
| completed_at | TIMESTAMPTZ | NULL | Run completion time |
| reviewed_by | UUID | FK -> users.id, NULL | Reviewer |
| reviewed_at | TIMESTAMPTZ | NULL | Review timestamp |
| created_at | TIMESTAMPTZ | NOT NULL | Record creation timestamp |

**Indexes:**
- `idx_recon_records_org_merchant` on (organization_id, merchant_id)
- `idx_recon_records_settlement` on (settlement_id)
- `idx_recon_records_status` on (status) WHERE status IN ('requires_review', 'running')
- `idx_recon_records_period` on (period_start, period_end)

**Lifecycle:** running -> completed/failed/requires_review. Records requiring review need manual resolution.

**Retention:** 7 years.

**Mutability:** Status updates during run. Results populate on completion. Reviewed fields set on manual review.

---

### 2.24 RiskEvent

Records risk-related events and signals during payment processing.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, NOT NULL | Unique identifier |
| organization_id | UUID | FK -> organizations.id, NOT NULL | Owning organization |
| payment_intent_id | UUID | FK -> payment_intents.id, NULL | Associated payment intent |
| payment_attempt_id | UUID | FK -> payment_attempts.id, NULL | Associated attempt |
| customer_id | UUID | FK -> customers.id, NULL | Associated customer |
| type | ENUM | NOT NULL | velocity_check, amount_check, device_check, behavior_check, rule_trigger, ml_score |
| severity | ENUM | NOT NULL | info, low, medium, high, critical |
| signal | VARCHAR(100) | NOT NULL | Signal name |
| value | TEXT | NOT NULL | Signal value |
| threshold | TEXT | NULL | Threshold that triggered |
| details | JSONB | NOT NULL | Full signal details |
| action_taken | ENUM | NOT NULL | none, flag, challenge, block, manual_review |
| created_at | TIMESTAMPTZ | NOT NULL | Record creation timestamp |

**Indexes:**
- `idx_risk_events_payment_intent` on (payment_intent_id)
- `idx_risk_events_customer` on (customer_id)
- `idx_risk_events_type_severity` on (type, severity)
- `idx_risk_events_created_at` on (created_at)

**Partitioning:** Range partitioned by created_at (monthly).

**Lifecycle:** Created during payment risk evaluation. Immutable.

**Retention:** 3 years.

**Mutability:** Completely immutable. Write-once record.

---

### 2.25 FraudDecision

Records the aggregate fraud/risk decision for a payment attempt.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, NOT NULL | Unique identifier |
| organization_id | UUID | FK -> organizations.id, NOT NULL | Owning organization |
| payment_intent_id | UUID | FK -> payment_intents.id, NOT NULL | Payment intent |
| payment_attempt_id | UUID | FK -> payment_attempts.id, NOT NULL | Payment attempt |
| customer_id | UUID | FK -> customers.id, NULL | Customer |
| decision | ENUM | NOT NULL | approve, challenge, decline, manual_review |
| risk_score | DECIMAL(5,4) | NOT NULL | Composite risk score (0.0000 to 1.0000) |
| confidence | DECIMAL(5,4) | NOT NULL | Decision confidence |
| model_version | VARCHAR(50) | NOT NULL | ML model version |
| signals | JSONB | NOT NULL | All signals evaluated |
| rules_triggered | JSONB | NOT NULL | Rules that fired |
| explanation | TEXT | NOT NULL | Human-readable explanation |
| override_by | UUID | FK -> users.id, NULL | User who overrode decision |
| override_reason | TEXT | NULL | Override reason |
| latency_us | INTEGER | NOT NULL | Decision latency in microseconds |
| created_at | TIMESTAMPTZ | NOT NULL | Record creation timestamp |

**Indexes:**
- `idx_fraud_decisions_intent` on (payment_intent_id)
- `idx_fraud_decisions_attempt` on (payment_attempt_id)
- `idx_fraud_decisions_customer` on (customer_id)
- `idx_fraud_decisions_decision` on (decision, created_at)
- `idx_fraud_decisions_score` on (risk_score) WHERE risk_score > 0.7

**Lifecycle:** Created once per payment attempt. Immutable except for override fields.

**Retention:** 5 years.

**Mutability:** Override fields can be set once (manual review outcome). All other fields immutable.

---

### 2.26 LedgerAccount

Double-entry accounting account.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, NOT NULL | Unique identifier |
| organization_id | UUID | FK -> organizations.id, NULL | Owning organization (NULL for system accounts) |
| merchant_id | UUID | FK -> merchants.id, NULL | Merchant (NULL for org/system accounts) |
| code | VARCHAR(50) | NOT NULL | Account code |
| name | VARCHAR(255) | NOT NULL | Account name |
| type | ENUM | NOT NULL | asset, liability, equity, revenue, expense |
| category | ENUM | NOT NULL | merchant_balance, provider_receivable, platform_revenue, fees, taxes, suspense |
| currency | VARCHAR(3) | NOT NULL | Account currency |
| balance | BIGINT | NOT NULL DEFAULT 0 | Current balance (debit-positive for assets/expenses, credit-positive for liabilities/revenue/equity) |
| status | ENUM | NOT NULL | active, frozen, closed |
| parent_account_id | UUID | FK -> ledger_accounts.id, NULL | Parent account for hierarchy |
| metadata | JSONB | NOT NULL DEFAULT '{}' | Additional metadata |
| created_at | TIMESTAMPTZ | NOT NULL | Record creation timestamp |
| updated_at | TIMESTAMPTZ | NOT NULL | Last modification timestamp |

**Indexes:**
- `idx_ledger_accounts_org_merchant` on (organization_id, merchant_id)
- `idx_ledger_accounts_code` UNIQUE on (organization_id, code)
- `idx_ledger_accounts_type` on (type)
- `idx_ledger_accounts_category` on (category)

**Critical Rule:** Balance is NEVER directly mutated. It is only updated through journal entries. An application-level trigger or constraint ensures balance = SUM(debits) - SUM(credits) for the account.

**Lifecycle:** Created during merchant onboarding. Frozen if suspicious activity. Closed when merchant departs.

**Retention:** Indefinite (accounting requirement).

**Mutability:** name, metadata are mutable. Balance only through journal entries. Type and currency are immutable.

---

### 2.27 JournalEntry

Represents a complete double-entry transaction.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, NOT NULL | Unique identifier |
| organization_id | UUID | FK -> organizations.id, NULL | Owning organization |
| entry_number | BIGINT | NOT NULL | Sequential entry number |
| type | ENUM | NOT NULL | payment_capture, refund, fee, settlement, adjustment, correction |
| description | TEXT | NOT NULL | Entry description |
| reference_type | VARCHAR(50) | NOT NULL | Source entity type (payment, refund, settlement) |
| reference_id | UUID | NOT NULL | Source entity ID |
| currency | VARCHAR(3) | NOT NULL | Entry currency |
| total_amount | BIGINT | NOT NULL | Total debit/credit amount |
| status | ENUM | NOT NULL | posted, reversed |
| reversed_by | UUID | FK -> journal_entries.id, NULL | Reversing entry |
| posted_at | TIMESTAMPTZ | NOT NULL | Posting timestamp |
| effective_date | DATE | NOT NULL | Business effective date |
| created_by | VARCHAR(100) | NOT NULL | System or user that created |
| created_at | TIMESTAMPTZ | NOT NULL | Record creation timestamp |

**Indexes:**
- `idx_journal_entries_org` on (organization_id)
- `idx_journal_entries_reference` on (reference_type, reference_id)
- `idx_journal_entries_type` on (type, posted_at)
- `idx_journal_entries_number` UNIQUE on (entry_number)
- `idx_journal_entries_effective_date` on (effective_date)

**Critical Rule:** Every journal entry MUST have lines that balance (total debits = total credits). This is enforced by a database constraint/trigger.

**Lifecycle:** Created and immediately posted. Can be reversed (not deleted) by a compensating entry.

**Retention:** Indefinite (accounting requirement, minimum 10 years).

**Mutability:** Completely immutable. Corrections made through reversing entries.

---

### 2.28 JournalLine

Individual line within a journal entry (debit or credit to an account).

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, NOT NULL | Unique identifier |
| journal_entry_id | UUID | FK -> journal_entries.id, NOT NULL | Parent entry |
| ledger_account_id | UUID | FK -> ledger_accounts.id, NOT NULL | Target account |
| type | ENUM | NOT NULL | debit, credit |
| amount | BIGINT | NOT NULL, CHECK > 0 | Amount (always positive) |
| currency | VARCHAR(3) | NOT NULL | Currency |
| description | TEXT | NULL | Line description |
| created_at | TIMESTAMPTZ | NOT NULL | Record creation timestamp |

**Indexes:**
- `idx_journal_lines_entry` on (journal_entry_id)
- `idx_journal_lines_account` on (ledger_account_id, created_at)
- `idx_journal_lines_account_type` on (ledger_account_id, type)

**Critical Rule:** Within a journal entry, SUM(debit amounts) MUST equal SUM(credit amounts). Enforced by trigger.

**Lifecycle:** Created with journal entry. Immutable.

**Retention:** Same as journal entry (indefinite).

**Mutability:** Completely immutable.

---

### 2.29 AuditLog

Records all significant actions in the system for compliance and forensics.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, NOT NULL | Unique identifier |
| organization_id | UUID | FK -> organizations.id, NULL | Organization context |
| actor_type | ENUM | NOT NULL | user, api_key, system, provider |
| actor_id | VARCHAR(255) | NOT NULL | Actor identifier |
| action | VARCHAR(100) | NOT NULL | Action performed |
| resource_type | VARCHAR(50) | NOT NULL | Resource type affected |
| resource_id | UUID | NOT NULL | Resource identifier |
| changes | JSONB | NULL | Before/after state |
| context | JSONB | NOT NULL | Request context (IP, user agent, request ID) |
| result | ENUM | NOT NULL | success, failure, denied |
| failure_reason | TEXT | NULL | Why action failed |
| ip_address | INET | NULL | Actor's IP address |
| user_agent | TEXT | NULL | Actor's user agent |
| request_id | UUID | NULL | Correlation request ID |
| created_at | TIMESTAMPTZ | NOT NULL | Event timestamp |

**Indexes:**
- `idx_audit_logs_org` on (organization_id)
- `idx_audit_logs_actor` on (actor_type, actor_id)
- `idx_audit_logs_resource` on (resource_type, resource_id)
- `idx_audit_logs_action` on (action, created_at)
- `idx_audit_logs_created_at` on (created_at)

**Partitioning:** Range partitioned by created_at (monthly).

**Lifecycle:** Created for every auditable action. Immutable. Never deleted from hot storage during retention period.

**Retention:** 8 years (regulatory requirement).

**Mutability:** Completely immutable. Write-once, append-only.

---

## 3. Entity Relationship Summary

```
Organization
├── Merchant (1:N)
│   ├── Customer (1:N)
│   │   ├── PaymentMethod (1:N)
│   │   └── Subscription (1:N)
│   ├── PaymentIntent (1:N)
│   │   ├── PaymentAttempt (1:N)
│   │   │   ├── RoutingDecision (1:1)
│   │   │   ├── FraudDecision (1:1)
│   │   │   └── ProviderTransaction (1:N)
│   │   └── Payment (0:1)
│   │       ├── Refund (0:N)
│   │       ├── Dispute (0:N)
│   │       └── SettlementLine (0:N)
│   ├── ProviderAccount (1:N)
│   ├── RoutingRule (0:N)
│   ├── Settlement (0:N)
│   │   └── SettlementLine (1:N)
│   ├── ReconciliationRecord (0:N)
│   ├── Invoice (0:N)
│   └── LedgerAccount (1:N)
├── User (1:N)
├── APIKey (1:N)
└── AuditLog (1:N)

Provider
├── ProviderAccount (1:N)
├── ProviderTransaction (1:N)
├── WebhookEvent (1:N)
└── Settlement (1:N)

LedgerAccount
└── JournalLine (1:N)
    └── JournalEntry (N:1)

RiskEvent (standalone, linked by payment_intent_id/customer_id)
EventLog (outbound webhook delivery tracking)
```

## 4. Database Conventions

### 4.1 Naming

- Tables: plural snake_case (payment_intents, journal_entries)
- Columns: singular snake_case (created_at, organization_id)
- Indexes: idx_{table}_{columns} (idx_payments_org_merchant)
- Foreign keys: fk_{table}_{referenced_table} (fk_payments_payment_intents)
- Constraints: chk_{table}_{constraint} (chk_refunds_positive_amount)

### 4.2 Common Patterns

- All tables have `id` (UUIDv7) as primary key
- All tables have `created_at` TIMESTAMPTZ NOT NULL DEFAULT NOW()
- Mutable tables have `updated_at` TIMESTAMPTZ NOT NULL DEFAULT NOW() with trigger
- Multi-tenant tables have `organization_id` as first column after id
- Soft-deletable tables have `deleted_at` TIMESTAMPTZ NULL
- Financial tables are partitioned by created_at (monthly)
- All JSONB columns have NOT NULL DEFAULT '{}' or NOT NULL constraints

### 4.3 Audit Triggers

Every table with mutable data has an audit trigger that:
1. Captures the old and new row state
2. Identifies the actor (from session variable set by application)
3. Writes to audit_logs table
4. Records the specific fields that changed

### 4.4 Row-Level Security

```sql
-- Example RLS policy
ALTER TABLE payment_intents ENABLE ROW LEVEL SECURITY;

CREATE POLICY merchant_isolation ON payment_intents
    USING (organization_id = current_setting('app.current_org_id')::uuid);
```

Every multi-tenant table has RLS policies ensuring queries are scoped to the authenticated organization.
