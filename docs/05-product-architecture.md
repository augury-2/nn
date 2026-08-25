# PAYOS - Product Architecture

## Part IV: Full Product Stack Design

---

## Product Portfolio Overview

PAYOS is designed as a modular financial operating system with nine core products, each addressing a distinct customer problem while sharing underlying infrastructure (data layer, provider adapters, reconciliation engine, analytics).

**Launch Sequence (Priority Order)**:

| Priority | Product | Phase | Revenue Model |
|----------|---------|-------|---------------|
| 1 | PAYOS Accept | Phase 1-2 | Per transaction |
| 2 | PAYOS Route | Phase 2-3 | Per routed transaction |
| 3 | PAYOS Recover | Phase 2-3 | % of recovered revenue |
| 4 | PAYOS Reconcile | Phase 3 | Monthly platform fee |
| 5 | PAYOS Bill | Phase 3-4 | % of recurring revenue managed |
| 6 | PAYOS Risk | Phase 4 | Per transaction screened |
| 7 | PAYOS Payouts | Phase 4-5 | Per payout + % |
| 8 | PAYOS Treasury | Phase 5-6 | Yield sharing + platform fee |
| 9 | PAYOS Capital | Phase 6 | % of capital deployed |

---

## 1. PAYOS Accept

### Customer Problem

Merchants need to accept payments through multiple providers but face:
- Different APIs, SDKs, and integration patterns for each provider
- 2-6 weeks engineering time per new provider integration
- Ongoing maintenance burden (API changes, deprecations, new features)
- No unified view of payment status across providers
- Provider-specific error handling, retry logic, and webhook management

### User

- **Primary**: Engineering team (integration, maintenance)
- **Secondary**: Product team (checkout experience), Finance team (reporting)

### Workflow

```
Customer Initiates Payment
    -> Merchant sends payment request to PAYOS Accept API
    -> PAYOS normalizes payment request to internal format
    -> PAYOS selects provider (via Route module or merchant rules)
    -> PAYOS translates request to provider-specific format
    -> PAYOS sends request to selected provider
    -> Provider processes payment
    -> PAYOS receives provider response
    -> PAYOS normalizes response to unified format
    -> PAYOS sends webhook to merchant
    -> Merchant receives standardized success/failure notification
```

### APIs

**Core Endpoints**:
```
POST   /v1/payments                    # Create a payment
GET    /v1/payments/{id}               # Get payment status
POST   /v1/payments/{id}/capture       # Capture authorized payment
POST   /v1/payments/{id}/void          # Void authorized payment
POST   /v1/payments/{id}/refund        # Initiate refund
GET    /v1/payments/{id}/refunds       # List refunds for payment
POST   /v1/payment-methods             # Tokenize payment method
GET    /v1/payment-methods/{id}        # Get stored payment method
DELETE /v1/payment-methods/{id}        # Remove stored payment method
POST   /v1/payment-links               # Create payment link
GET    /v1/webhooks                    # List webhook endpoints
POST   /v1/webhooks                    # Register webhook endpoint
```

**Key Request Schema (Create Payment)**:
```json
{
  "amount": 10000,
  "currency": "INR",
  "payment_method": {
    "type": "card",
    "card": {
      "number": "4111111111111111",
      "exp_month": 12,
      "exp_year": 2025,
      "cvv": "123"
    }
  },
  "customer": {
    "id": "cust_abc123",
    "email": "customer@example.com"
  },
  "metadata": {
    "order_id": "order_xyz789"
  },
  "routing_preferences": {
    "provider": "auto",
    "fallback": true
  }
}
```

### UI Components

- **Merchant Dashboard**: Transaction list, search, filters, status tracking
- **Drop-in Checkout Widget**: Embeddable payment form (cards, UPI, wallets, net banking)
- **Payment Links Page**: Create and manage payment links
- **Integration Setup Wizard**: Provider credential management, webhook configuration

### Infrastructure

- **API Gateway**: Rate limiting, authentication, request validation
- **Provider Adapter Layer**: Standardized interface with provider-specific implementations
- **Token Vault**: PCI-compliant storage of payment credentials (encrypted at rest, HSM-backed keys)
- **Webhook Engine**: Reliable delivery with retry, signature verification, delivery tracking
- **Idempotency Store**: Prevent duplicate payments (Redis-backed with configurable TTL)
- **Event Bus**: Async processing of payment lifecycle events

### Dependencies

- Provider API credentials (merchant's existing agreements)
- PCI DSS compliance (Level 1 for vault, SAQ-A for checkout widget)
- Network connectivity to provider APIs (low-latency, redundant)
- Database for transaction state (PostgreSQL with read replicas)
- Cache for session data and idempotency (Redis cluster)

### Regulatory Implications

- PCI DSS Level 1 compliance required for token vault
- RBI data localization (payment data stored in India for Indian transactions)
- RBI PA/PG guidelines compliance
- Strong Customer Authentication (SCA) for applicable geographies (EU/UK)
- Consumer data protection (DPDP Act in India, GDPR for EU customers)

### Pricing

| Tier | Per Transaction | Monthly Minimum | Includes |
|------|----------------|-----------------|----------|
| Starter | INR 2.00 | None | Basic orchestration, 2 providers |
| Growth | INR 1.50 | INR 10,000 | All providers, basic routing, analytics |
| Enterprise | INR 0.80-1.20 | INR 50,000 | Custom SLAs, dedicated support, all features |

### Competitive Alternatives

- Direct integration with each provider (free but high engineering cost)
- Spreedly ($0.03-0.10/tx, vault + basic routing)
- Hyperswitch (open source, self-hosted, operational cost)

### Launch Sequence

- **Phase 1**: 3 provider adapters (Razorpay, Cashfree, PayU), card + UPI support, basic API
- **Phase 2**: 5+ providers, all Indian payment methods, checkout widget, webhooks, dashboard
- **Phase 3**: International providers, multi-currency, advanced token management

---

## 2. PAYOS Route

### Customer Problem

Merchants with multiple providers cannot determine which provider will give the best outcome (highest success rate, lowest cost, fastest processing) for any given transaction. They use static rules that become stale and cannot adapt to real-time conditions.

### User

- **Primary**: Finance/payments team (routing configuration)
- **Secondary**: Engineering team (integration of routing logic), Data team (analysis)

### Workflow

```
Payment Request Received
    -> Route module evaluates transaction attributes
    -> Route checks provider availability/health
    -> Route applies merchant rules (constraints)
    -> Route applies ML model (recommendation)
    -> Route selects optimal provider
    -> If primary provider fails -> Route selects fallback
    -> Route logs decision and outcome for model training
    -> Route updates provider performance metrics
```

### APIs

```
POST   /v1/routing/decide               # Get routing decision for a transaction
GET    /v1/routing/rules                 # List merchant routing rules
POST   /v1/routing/rules                 # Create routing rule
PUT    /v1/routing/rules/{id}           # Update routing rule
DELETE /v1/routing/rules/{id}           # Delete routing rule
GET    /v1/routing/performance           # Provider performance metrics
GET    /v1/routing/analytics             # Routing decision analytics
POST   /v1/routing/simulate             # Simulate routing for historical data
GET    /v1/routing/providers             # List available providers with health
```

### UI Components

- **Routing Dashboard**: Real-time routing decisions visualization, provider performance
- **Rules Builder**: Visual interface for creating/editing routing rules
- **Performance Comparison**: Side-by-side provider performance charts
- **Simulation Tool**: "What-if" analysis on historical data with different routing strategies
- **A/B Testing Interface**: Configure and monitor routing experiments

### Infrastructure

- **Decision Engine**: Sub-50ms routing decisions (in-memory model serving)
- **Feature Store**: Real-time feature computation (provider latency, success rate, cost)
- **Model Registry**: ML model versioning, A/B testing, canary deployment
- **Performance Tracker**: Real-time provider health monitoring (circuit breaker pattern)
- **Rules Engine**: Deterministic rule evaluation (priority-ordered, constraint-based)
- **Analytics Pipeline**: Decision logging, outcome tracking, model training data

### Dependencies

- PAYOS Accept (provides transaction data and routing interface)
- Historical transaction data (minimum 10,000 transactions for basic model)
- Provider health monitoring (ping/heartbeat endpoints or derived from transaction outcomes)
- ML infrastructure (model training pipeline, feature computation, serving)

### Regulatory Implications

- Must be transparent about routing decisions (merchants can audit)
- Cannot route to providers merchant has not authorized
- Must respect merchant's provider agreements (volume commitments, exclusivity)
- Data usage for model training must comply with privacy regulations

### Pricing

| Model | Price | Justification |
|-------|-------|---------------|
| Basic (rules-only) | Included with Accept | Table stakes for orchestration |
| Intelligent (ML-based) | INR 0.50/routed transaction | Measurable success rate improvement |
| Enterprise (custom models) | INR 0.30-0.80/tx + platform fee | Volume discount + dedicated optimization |
| Performance-based | 10-20% of incremental revenue | Aligned incentives for large merchants |

### Competitive Alternatives

- Juspay routing (enterprise, custom, rules-based)
- Hyperswitch routing (open source, basic)
- Primer workflows (rules + fallback)
- In-house routing rules (free but maintenance-heavy)

### Launch Sequence

- **Phase 2**: Rules-based routing (if/then/else), basic fallback, provider health monitoring
- **Phase 3**: Statistical routing (historical success rate weighting), A/B testing framework
- **Phase 4**: ML routing (contextual bandits, gradient boosting), full simulation tools
- **Phase 5**: Autonomous optimization (RL-based, continuously self-improving)

---

## 3. PAYOS Recover

### Customer Problem

5-15% of payment attempts fail. Of those, 30-70% are recoverable through intelligent retry strategies. Merchants either do not retry, retry naively (same provider, same time), or use basic dunning that under-recovers.

### User

- **Primary**: Finance/revenue team (recovery metrics, churn reduction)
- **Secondary**: Product team (customer communication), Engineering team (integration)

### Workflow

```
Payment Fails
    -> Recover analyzes failure reason (soft decline, timeout, auth failure, etc.)
    -> Recover classifies recoverability (recoverable, uncertain, not recoverable)
    -> For recoverable failures:
        -> Determine optimal retry strategy:
            - Same provider, immediate retry (for transient failures)
            - Different provider, immediate (for provider-specific issues)
            - Same/different provider, delayed (for issuer-side issues)
            - Customer notification (for card expiry, insufficient funds)
        -> Execute retry according to strategy
        -> If retry succeeds: log recovery, notify merchant
        -> If retry fails: try next strategy in cascade
        -> After all strategies exhausted: mark as unrecoverable, notify merchant
    -> For subscription/recurring:
        -> Implement smart dunning schedule
        -> Optimize retry timing based on customer behavior
        -> Send payment update requests to customer when appropriate
```

### APIs

```
POST   /v1/recover/initiate              # Trigger recovery for a failed payment
GET    /v1/recover/attempts/{payment_id}  # Get recovery attempts for a payment
GET    /v1/recover/analytics              # Recovery performance metrics
PUT    /v1/recover/config                 # Configure recovery strategy
GET    /v1/recover/config                 # Get current recovery configuration
POST   /v1/recover/dunning/schedule       # Set dunning schedule
GET    /v1/recover/dunning/{customer_id}  # Get dunning status for customer
POST   /v1/recover/simulate               # Simulate recovery on historical failures
```

### UI Components

- **Recovery Dashboard**: Recovery rate trends, revenue recovered, strategy performance
- **Dunning Manager**: Configure dunning schedules, email/SMS templates, timing
- **Recovery Timeline**: Per-transaction recovery attempt history
- **Customer Communication Templates**: Editable templates for payment failure notifications
- **Strategy Builder**: Configure retry strategies (timing, provider selection, escalation)

### Infrastructure

- **Failure Classifier**: ML model to categorize failure reasons and predict recoverability
- **Retry Scheduler**: Distributed job scheduler for delayed retries (precise timing)
- **Strategy Engine**: Decision tree for retry strategy selection
- **Communication Engine**: Email/SMS/push notification delivery for dunning
- **Outcome Tracker**: Track recovery attempts and correlate with success
- **Smart Timing Model**: Predict optimal retry time based on historical patterns

### Dependencies

- PAYOS Accept (retry execution through existing provider adapters)
- PAYOS Route (select alternative provider for cross-provider retry)
- Failure reason data (mapped from provider-specific error codes)
- Customer communication channels (email/SMS integration)
- Scheduling infrastructure (reliable delayed job execution)

### Regulatory Implications

- Must respect customer communication preferences (opt-out)
- Retry attempts must comply with card scheme rules (limited retries for hard declines)
- Cannot charge customer without valid authorization
- Dunning communications must comply with consumer protection regulations
- RBI recurring payment guidelines affect auto-retry behavior

### Pricing

| Model | Price | Justification |
|-------|-------|---------------|
| Success-based | 15-25% of recovered revenue | Pure upside, no risk to merchant |
| Per-attempt | INR 1.00-3.00 per retry attempt | Predictable cost |
| Platform fee | INR 5,000-25,000/month + success fee | Hybrid for large merchants |

### Competitive Alternatives

- Stripe Billing (built-in retry for Stripe payments only)
- Recurly/Chargebee (dunning features for subscriptions)
- Churnkey/ProfitWell Retain (recovery-focused tools)
- In-house retry logic (limited, single-provider)

### Launch Sequence

- **Phase 2**: Basic retry (same provider, configurable timing), failure classification
- **Phase 3**: Cross-provider retry, smart timing, basic dunning
- **Phase 4**: ML-optimized recovery, predictive timing, customer communication automation
- **Phase 5**: Fully autonomous recovery engine with self-improving strategies

---

## 4. PAYOS Bill

### Customer Problem

Subscription and recurring billing requires managing complex logic: plan creation, upgrades/downgrades, prorations, trials, dunning, invoicing, tax calculation, and multi-currency pricing. Most merchants either build this in-house (expensive) or use specialized billing tools that do not integrate well with their payment orchestration.

### User

- **Primary**: Product team (plan design, pricing experiments)
- **Secondary**: Finance team (revenue recognition, invoicing), Engineering team (integration)

### Workflow

```
Subscription Lifecycle:
    Create Plan -> Customer Subscribes -> Generate Invoice -> Collect Payment
    -> Handle Failures (via Recover) -> Renewal -> Plan Change (upgrade/downgrade)
    -> Proration Calculation -> Invoice Adjustment -> Cancellation -> Final Invoice

Invoice Lifecycle:
    Generate Invoice -> Apply Line Items -> Calculate Tax -> Apply Discounts/Credits
    -> Send Invoice -> Collect Payment -> Reconcile -> Revenue Recognition
```

### APIs

```
# Plans and Pricing
POST   /v1/billing/plans                    # Create subscription plan
GET    /v1/billing/plans                    # List plans
PUT    /v1/billing/plans/{id}              # Update plan
POST   /v1/billing/prices                   # Create price (per plan)

# Subscriptions
POST   /v1/billing/subscriptions            # Create subscription
GET    /v1/billing/subscriptions/{id}      # Get subscription
PUT    /v1/billing/subscriptions/{id}      # Update (upgrade/downgrade)
DELETE /v1/billing/subscriptions/{id}      # Cancel subscription
POST   /v1/billing/subscriptions/{id}/pause # Pause subscription

# Invoices
GET    /v1/billing/invoices                 # List invoices
GET    /v1/billing/invoices/{id}           # Get invoice
POST   /v1/billing/invoices/{id}/pay       # Manually trigger payment
POST   /v1/billing/invoices/{id}/void      # Void invoice

# Metered/Usage Billing
POST   /v1/billing/usage                    # Report usage event
GET    /v1/billing/usage/{subscription_id} # Get usage summary

# Credits and Coupons
POST   /v1/billing/credits                  # Issue credit
POST   /v1/billing/coupons                  # Create coupon
```

### UI Components

- **Plan Builder**: Visual interface for creating and managing subscription plans
- **Subscription Manager**: View/modify individual subscriptions
- **Invoice Dashboard**: Invoice list, status tracking, manual actions
- **Revenue Analytics**: MRR, ARR, churn, expansion revenue charts
- **Coupon/Credit Manager**: Create and track discounts
- **Tax Configuration**: Set tax rules by geography

### Infrastructure

- **Billing Engine**: State machine for subscription lifecycle
- **Proration Calculator**: Accurate pro-rata calculations for plan changes
- **Invoice Generator**: Automated invoice creation on billing cycle
- **Tax Engine**: Tax rate lookup and calculation (integration-ready for external tax services)
- **Usage Aggregator**: Real-time usage event processing for metered billing
- **Revenue Recognition Engine**: Deferred revenue tracking, ASC 606 compliance

### Dependencies

- PAYOS Accept (payment collection for invoices)
- PAYOS Recover (failed payment recovery for subscriptions)
- PAYOS Reconcile (matching payments to invoices)
- Tax service integration (for accurate tax calculation)
- Email/notification service (invoice delivery)

### Regulatory Implications

- RBI recurring payment mandate (e-mandate registration, pre-debit notification)
- Consumer cancellation rights (varies by jurisdiction)
- Invoice format requirements (GST compliance in India)
- Revenue recognition standards (ASC 606 / Ind AS 115)
- Auto-renewal disclosure requirements

### Pricing

| Tier | Price | Includes |
|------|-------|----------|
| Starter | 0.5% of billing volume | Basic plans, invoicing, dunning |
| Growth | 0.4% of billing volume + INR 15,000/mo | Usage billing, advanced proration, analytics |
| Enterprise | 0.3% + INR 50,000/mo | Custom workflows, revenue recognition, multi-entity |

### Competitive Alternatives

- Chargebee ($249-$549/mo + overage)
- Recurly ($0.10/tx + platform fee)
- Stripe Billing (0.5-0.8% of billing volume)
- Zuora (enterprise, custom pricing)
- In-house (high engineering cost)

### Launch Sequence

- **Phase 3**: Basic subscription management, plan creation, invoicing, integration with Recover
- **Phase 4**: Usage-based billing, proration, coupons/credits, advanced analytics
- **Phase 5**: Revenue recognition, multi-entity billing, enterprise features

---

## 5. PAYOS Reconcile

### Customer Problem

Multi-provider merchants spend days each month manually reconciling transactions across providers, bank accounts, and internal records. Discrepancies go undetected, settlement amounts are unverified, and financial close takes weeks instead of days.

### User

- **Primary**: Finance/accounting team (daily reconciliation, month-end close)
- **Secondary**: Operations team (dispute investigation), Engineering team (integration)

### Workflow

```
Daily Reconciliation:
    Ingest Provider Settlement Files -> Ingest Bank Statements
    -> Match Transactions (provider <-> PAYOS records)
    -> Match Settlements (provider settlement <-> bank credit)
    -> Identify Discrepancies -> Auto-resolve known patterns
    -> Flag exceptions for manual review -> Generate reconciliation report

Month-End Close:
    Aggregate daily reconciliation -> Generate period summary
    -> Calculate net position per provider -> Verify fee calculations
    -> Generate accounting entries -> Export to accounting system
```

### APIs

```
POST   /v1/reconcile/ingest/settlement     # Upload settlement file
POST   /v1/reconcile/ingest/bank-statement # Upload bank statement
POST   /v1/reconcile/run                    # Trigger reconciliation
GET    /v1/reconcile/status                 # Get reconciliation status
GET    /v1/reconcile/discrepancies          # List unresolved discrepancies
PUT    /v1/reconcile/discrepancies/{id}    # Resolve discrepancy
GET    /v1/reconcile/reports               # List reconciliation reports
GET    /v1/reconcile/reports/{id}          # Get specific report
GET    /v1/reconcile/summary               # Period summary
POST   /v1/reconcile/export                # Export to accounting system
```

### UI Components

- **Reconciliation Dashboard**: Daily/weekly/monthly reconciliation status, match rates
- **Discrepancy Viewer**: Unmatched transactions with investigation tools
- **Settlement Tracker**: Expected vs. actual settlements by provider
- **Fee Analyzer**: Provider fee verification and anomaly detection
- **Accounting Export**: One-click export to Tally, QuickBooks, Zoho Books
- **Audit Trail**: Complete history of reconciliation actions and resolutions

### Infrastructure

- **Ingestion Pipeline**: Parse settlement files from multiple providers (CSV, XLSX, API, SFTP)
- **Matching Engine**: Multi-key matching (transaction ID, amount, date, reference)
- **Fuzzy Matching**: Handle near-matches (rounding differences, timezone offsets, FX)
- **Rule Engine**: Auto-resolve known discrepancy patterns
- **Reporting Engine**: Generate reconciliation reports, exportable in multiple formats
- **Scheduler**: Automated daily reconciliation on settlement file availability

### Dependencies

- PAYOS Accept (internal transaction records as source of truth)
- Provider settlement data (API access or file upload)
- Bank statement data (API integration or file upload)
- Accounting system integration (Tally, QuickBooks, Zoho, SAP)

### Regulatory Implications

- Financial record keeping requirements (7-10 year retention)
- Audit trail requirements (SOX for US-listed, Companies Act for India)
- GST reconciliation requirements (GSTR-1, GSTR-2B matching in India)
- RBI reporting requirements for payment aggregators

### Pricing

| Tier | Monthly Fee | Includes |
|------|-------------|----------|
| Starter | INR 5,000 | 2 providers, daily reconciliation, basic reports |
| Growth | INR 15,000 | 5 providers, auto-resolve, accounting export |
| Enterprise | INR 50,000+ | Unlimited providers, custom rules, API integrations, SLA |

### Competitive Alternatives

- Manual spreadsheets (free but 2-10 person-days/month)
- Recon tools (Cointab, Khatabook Business, custom scripts)
- Provider-specific reconciliation (only reconciles their transactions)
- ERP modules (SAP, Oracle - expensive, complex)

### Launch Sequence

- **Phase 3**: Basic 3-way reconciliation (PAYOS records vs. provider vs. bank), manual upload
- **Phase 4**: Automated ingestion, fuzzy matching, auto-resolution, accounting export
- **Phase 5**: Real-time reconciliation, predictive settlement, multi-entity support

---

## 6. PAYOS Risk

### Customer Problem

Fraud costs merchants 1-3% of revenue. False positives (legitimate transactions blocked) cost even more. Multi-provider merchants have fragmented risk data, making it harder to detect cross-provider fraud patterns.

### User

- **Primary**: Risk/fraud team (rule management, review queues)
- **Secondary**: Finance team (chargeback management), Operations (dispute handling)

### Workflow

```
Transaction Screening:
    Payment Request -> Risk Score Calculation
    -> Apply Rules + ML Model -> Decision (approve/decline/review)
    -> If review: Queue for manual review
    -> Post-decision monitoring
    -> Outcome feedback (chargeback/dispute) -> Model retraining

Chargeback Management:
    Chargeback Notification -> Match to original transaction
    -> Auto-generate evidence package -> Submit representment
    -> Track outcome -> Update risk models
```

### APIs

```
POST   /v1/risk/screen                     # Screen a transaction
GET    /v1/risk/score/{payment_id}        # Get risk score for payment
GET    /v1/risk/rules                      # List risk rules
POST   /v1/risk/rules                      # Create risk rule
PUT    /v1/risk/rules/{id}                # Update risk rule
GET    /v1/risk/review-queue               # Get transactions pending review
POST   /v1/risk/review/{id}/approve       # Approve from review queue
POST   /v1/risk/review/{id}/decline       # Decline from review queue
GET    /v1/risk/chargebacks                # List chargebacks
POST   /v1/risk/chargebacks/{id}/respond  # Submit chargeback response
GET    /v1/risk/analytics                  # Risk analytics and trends
POST   /v1/risk/lists                      # Manage allow/block lists
```

### UI Components

- **Risk Dashboard**: Fraud rate trends, false positive rates, chargeback rates
- **Review Queue**: Flagged transactions with customer/transaction context
- **Rules Manager**: Create and prioritize risk rules
- **Chargeback Center**: Manage disputes, submit evidence, track outcomes
- **Block/Allow Lists**: IP, email, card BIN, device fingerprint lists
- **Risk Insights**: Pattern detection, anomaly visualization

### Infrastructure

- **Scoring Engine**: Real-time risk scoring (<100ms latency)
- **Feature Store**: Real-time feature computation (velocity, device fingerprint, behavioral)
- **ML Models**: Fraud detection models (gradient boosting, neural networks)
- **Rules Engine**: Deterministic rule evaluation (velocity, lists, patterns)
- **Device Fingerprinting**: Browser/device identification for risk signals
- **Evidence Generator**: Auto-compile chargeback representment evidence

### Dependencies

- PAYOS Accept (transaction data for scoring)
- Device fingerprinting SDK (client-side data collection)
- External data sources (IP geolocation, email verification, phone verification)
- Chargeback notification feeds from card networks
- Historical fraud data for model training

### Regulatory Implications

- PCI DSS requirements for accessing card data in risk decisions
- Privacy regulations affecting data collection (fingerprinting, tracking)
- SCA exemption eligibility (risk-based authentication under PSD2)
- Consumer protection (cannot discriminate unfairly)
- Liability shifts under 3DS vs. non-3DS transactions

### Pricing

| Model | Price | Includes |
|-------|-------|----------|
| Basic screening | INR 0.50/transaction | Rules engine, basic ML, velocity checks |
| Advanced | INR 1.00-2.00/transaction | Full ML, device fingerprinting, chargeback management |
| Enterprise | Custom | Custom models, dedicated risk analyst support, SLAs |
| Chargeback guarantee | 0.5-1% of covered volume | PAYOS absorbs chargeback losses up to guarantee level |

### Competitive Alternatives

- Stripe Radar (built into Stripe, $0.05-0.07/tx for additional features)
- Signifyd (chargeback guarantee model)
- Riskified (enterprise fraud, guarantee model)
- Sift Science ($0.01-0.03/event)
- In-house rules (free but limited)

### Launch Sequence

- **Phase 4**: Basic risk rules, velocity checks, block/allow lists, manual review queue
- **Phase 4-5**: ML scoring, device fingerprinting, chargeback management
- **Phase 5-6**: Advanced ML, behavioral analytics, chargeback guarantee option

---

## 7. PAYOS Payouts

### Customer Problem

Marketplaces, platforms, and businesses need to disburse funds to sellers, partners, employees, or customers. This requires managing multiple disbursement methods, scheduling, compliance (KYC), split calculations, and payout reconciliation.

### User

- **Primary**: Finance/operations team (payout management)
- **Secondary**: Platform team (seller/partner experience), Compliance team (KYC)

### Workflow

```
Payout Lifecycle:
    Payout Initiated (manual/automatic) -> Validate Beneficiary
    -> Check KYC Status -> Calculate Splits/Fees -> Determine Payout Method
    -> Execute Disbursement -> Track Status -> Confirm Settlement
    -> Reconcile with Collections -> Generate Reports

Marketplace Flow:
    Buyer Payment Collected -> Platform Fee Deducted
    -> Commission Calculated -> Seller Payout Queued
    -> Payout Executed (bank transfer/UPI/wallet) -> Confirmation to Seller
```

### APIs

```
POST   /v1/payouts                          # Create payout
GET    /v1/payouts/{id}                    # Get payout status
GET    /v1/payouts                          # List payouts
POST   /v1/payouts/batch                    # Create batch payout
GET    /v1/payouts/batch/{id}              # Get batch status

# Beneficiaries
POST   /v1/payouts/beneficiaries            # Add beneficiary
GET    /v1/payouts/beneficiaries/{id}      # Get beneficiary
PUT    /v1/payouts/beneficiaries/{id}      # Update beneficiary
POST   /v1/payouts/beneficiaries/{id}/verify # Verify bank account

# Splits
POST   /v1/payouts/splits                   # Configure split rules
GET    /v1/payouts/splits                   # List split configurations
POST   /v1/payouts/splits/calculate        # Calculate split for transaction

# Schedules
POST   /v1/payouts/schedules               # Create payout schedule
GET    /v1/payouts/schedules               # List schedules
```

### UI Components

- **Payout Dashboard**: Pending, processing, completed, failed payouts
- **Beneficiary Manager**: Add/edit/verify beneficiaries
- **Split Configuration**: Visual split rule builder
- **Batch Payout Interface**: Upload and manage bulk payouts
- **Schedule Manager**: Configure automatic payout timing
- **Payout Reports**: Settlement reports, TDS certificates, reconciliation

### Infrastructure

- **Disbursement Engine**: Multi-method payout execution (NEFT, IMPS, UPI, bank transfer)
- **KYC Service**: Beneficiary verification (PAN, bank account, Aadhaar)
- **Split Calculator**: Real-time split computation per transaction
- **Scheduler**: Automated payout execution on configured cadence
- **Balance Manager**: Track available balance for payouts (collections - pending - reserved)
- **TDS Engine**: Tax deduction calculation and certificate generation

### Dependencies

- Banking partner integration (for fund disbursement)
- KYC verification APIs (PAN, bank account, Aadhaar)
- PAYOS Accept (collection data for split calculation)
- PAYOS Reconcile (matching payouts to collections)
- Fund holding account (escrow/nodal account)

### Regulatory Implications

- Payment aggregator regulations (RBI PA guidelines for holding funds)
- KYC/AML compliance for beneficiaries
- TDS deduction and reporting obligations
- Escrow/nodal account requirements
- FEMA compliance for cross-border payouts
- GST implications on platform fees

### Pricing

| Model | Price | Includes |
|-------|-------|----------|
| Per payout | INR 5-15 per payout | Bank transfer, UPI payout, status tracking |
| Platform | INR 10,000-50,000/month + per-payout | Splits, scheduling, KYC, bulk payouts |
| Volume | Negotiated (INR 2-5/payout at scale) | High-volume marketplace pricing |

### Competitive Alternatives

- Razorpay Route/RazorpayX (strong in India payouts)
- Cashfree Payouts (competitive, good API)
- Decentro (banking API for payouts)
- Direct bank integration (NEFT/IMPS APIs)

### Launch Sequence

- **Phase 4**: Basic payouts (bank transfer, UPI), beneficiary management, manual trigger
- **Phase 5**: Split calculations, scheduled payouts, batch, KYC integration
- **Phase 5-6**: Automated marketplace payouts, cross-border, advanced split logic

---

## 8. PAYOS Treasury

### Customer Problem

Businesses hold significant funds in settlement accounts, transit accounts, and operational accounts. These funds are often idle, earning minimal interest. Treasury optimization - knowing when funds arrive, when they need to be disbursed, and where to park them - is manual and suboptimal.

### User

- **Primary**: CFO/Treasury team (cash management, fund optimization)
- **Secondary**: Finance team (forecasting), Operations team (settlement tracking)

### Workflow

```
Treasury Operations:
    Predict Settlement Inflows (from PAYOS data)
    -> Predict Payout Outflows (from PAYOS Payouts schedule)
    -> Calculate Net Position by Day
    -> Recommend Fund Allocation (liquid funds, FD, sweep)
    -> Execute Allocation (API integration with banking partners)
    -> Monitor Returns -> Rebalance as needed

Cash Flow Forecasting:
    Historical Payment Data + Seasonality + Growth Trends
    -> Predict Daily/Weekly Cash Flows
    -> Alert on Cash Shortfalls
    -> Recommend Actions (delay payouts, accelerate collections)
```

### APIs

```
GET    /v1/treasury/balance                 # Current balance across accounts
GET    /v1/treasury/forecast                # Cash flow forecast
GET    /v1/treasury/settlements/expected    # Expected settlement schedule
POST   /v1/treasury/sweep                   # Execute fund sweep
GET    /v1/treasury/sweep/history          # Sweep history
GET    /v1/treasury/returns                 # Returns on parked funds
POST   /v1/treasury/alerts                  # Configure cash flow alerts
GET    /v1/treasury/analytics              # Treasury analytics
```

### UI Components

- **Treasury Dashboard**: Cash position, inflows, outflows, net position
- **Cash Flow Forecast**: Visual timeline of expected cash movements
- **Fund Allocation**: Current fund placement and returns
- **Settlement Calendar**: Expected settlements by provider and date
- **Alert Manager**: Cash flow threshold alerts
- **Returns Report**: Yield earned on optimized funds

### Infrastructure

- **Forecasting Engine**: Time-series prediction of cash flows
- **Sweep Engine**: Automated fund movement between accounts
- **Banking Integration**: APIs to banking partners for fund placement
- **Alert System**: Threshold monitoring and notification
- **Analytics Pipeline**: Historical returns analysis, optimization recommendations

### Dependencies

- PAYOS Accept (settlement data for inflow prediction)
- PAYOS Payouts (outflow schedule)
- PAYOS Reconcile (accurate position tracking)
- Banking partner APIs (for sweep execution)
- Investment product integrations (liquid funds, FDs)

### Regulatory Implications

- Investment advisory regulations (SEBI) if recommending specific instruments
- Escrow account regulations (cannot invest client funds without permission)
- Interest/yield sharing compliance
- Banking license considerations for fund management
- AML compliance for fund movements

### Pricing

| Model | Price | Justification |
|-------|-------|---------------|
| Yield sharing | 20-30% of incremental yield earned | Pure upside for merchant |
| Platform fee | INR 25,000-100,000/month | Forecasting, alerts, analytics |
| Hybrid | INR 10,000/month + 15% yield share | Base + performance |

### Competitive Alternatives

- Bank treasury management (relationship-based, manual)
- Treasury management systems (Kyriba, GTreasury - enterprise, expensive)
- RazorpayX (basic business banking with sweep)
- Manual fund management (spreadsheets + bank portals)

### Launch Sequence

- **Phase 5**: Cash flow forecasting, settlement calendar, basic analytics
- **Phase 6**: Fund sweep automation, yield optimization, banking integrations

---

## 9. PAYOS Capital

### Customer Problem

Growing businesses need working capital, but traditional lending is slow (weeks-months), requires extensive documentation, and doesn't account for real-time business performance. Merchants processing payments through PAYOS generate rich data that can be used for faster, more accurate underwriting.

### User

- **Primary**: Founder/CFO (capital needs)
- **Secondary**: Finance team (repayment management), Operations team (fund utilization)

### Workflow

```
Capital Lifecycle:
    Merchant Payment Data (continuous) -> Automated Underwriting
    -> Pre-qualified Offer Generation -> Merchant Reviews/Accepts Offer
    -> Funds Disbursed -> Automated Repayment (% of daily settlements)
    -> Repayment Tracking -> Re-qualification for next advance

Underwriting:
    Transaction Volume Trends + Success Rates + Seasonality + Industry Benchmarks
    -> Revenue Stability Score -> Growth Trajectory Score -> Risk Score
    -> Maximum Advance Amount -> Pricing (factor rate) -> Terms
    -> Offer Presented to Merchant
```

### APIs

```
GET    /v1/capital/eligibility              # Check eligibility and pre-qualified offers
GET    /v1/capital/offers                   # List available offers
POST   /v1/capital/offers/{id}/accept      # Accept offer
GET    /v1/capital/advances                 # List active advances
GET    /v1/capital/advances/{id}           # Get advance details
GET    /v1/capital/advances/{id}/repayments # Repayment history
GET    /v1/capital/analytics               # Capital utilization analytics
```

### UI Components

- **Capital Dashboard**: Eligibility, available offers, active advances
- **Offer Details**: Terms, pricing, repayment schedule, total cost
- **Repayment Tracker**: Daily repayment amounts, remaining balance, projected payoff
- **Eligibility Score**: Factors affecting eligibility and how to improve
- **History**: Past advances, repayment performance

### Infrastructure

- **Underwriting Engine**: Automated credit scoring based on payment data
- **Offer Generator**: Dynamic pricing and terms based on risk assessment
- **Disbursement Service**: Fund transfer to merchant account
- **Repayment Engine**: Automated deduction from daily settlements
- **Collections Service**: Handling for missed/delayed repayments
- **Reporting**: Regulatory reporting, portfolio analytics

### Dependencies

- PAYOS Accept (transaction data for underwriting)
- PAYOS Reconcile (accurate revenue data)
- PAYOS Treasury (fund management for capital pool)
- NBFC partnership (for lending license) OR own NBFC license
- Credit bureau integration (CIBIL, Experian)
- Fund source (warehouse facility, institutional capital)

### Regulatory Implications

- **Critical**: Requires NBFC license OR partnership with licensed NBFC
- RBI digital lending guidelines (2022)
- Fair lending practices
- Interest rate disclosure requirements
- Collection practices regulation
- Reporting to credit bureaus
- FLDG (First Loss Default Guarantee) guidelines

### Pricing

| Model | Price | Structure |
|-------|-------|-----------|
| Revenue-based advance | 1.1-1.4x factor rate | Repay fixed amount from daily settlements |
| Term loan | 12-24% APR | Fixed monthly repayments |
| Line of credit | 15-20% APR (drawn only) | Flexible draw-down and repayment |

### Competitive Alternatives

- Stripe Capital (Stripe merchants only)
- Razorpay Capital (Razorpay merchants only)
- Traditional banks (slow, documentation-heavy)
- Revenue-based financing (Velocity, GetVantage in India)
- NBFC lending (Lendingkart, Capital Float)

### Launch Sequence

- **Phase 6**: Partnership with NBFC, basic revenue-based advances, automated underwriting
- **Phase 6+**: Own NBFC license (if scale justifies), line of credit, expanded capital products

---

## Cross-Product Architecture

### Shared Infrastructure

All nine products share:

1. **Provider Adapter Layer**: Standardized connectors to payment providers
2. **Event Bus**: Pub/sub for cross-product communication
3. **Data Lake**: Unified transaction and financial data store
4. **Analytics Engine**: Shared reporting and visualization
5. **Authentication/Authorization**: Single merchant identity across all products
6. **Webhook System**: Unified event notification to merchants
7. **Audit Trail**: Immutable log of all financial operations
8. **Configuration Service**: Per-merchant settings for all products

### Data Flow Between Products

```
Accept --transaction-data--> Route (for routing decisions)
Accept --failed-payments---> Recover (for retry)
Accept --transaction-data--> Reconcile (as source of truth)
Accept --transaction-data--> Risk (for screening)
Accept --revenue-data------> Capital (for underwriting)
Accept --settlement-data---> Treasury (for forecasting)

Bill ---invoices----------->> Accept (for payment collection)
Bill ---subscription-data---> Recover (for recurring recovery)

Reconcile --settled-data----> Treasury (for cash position)
Reconcile --verified-data---> Capital (for underwriting accuracy)

Payouts ---outflow-schedule-> Treasury (for forecasting)
Payouts ---payout-data------> Reconcile (for matching)

Treasury --fund-position----> Capital (for available capital)
```

### Platform Economics

| Products Used | Avg Revenue/Merchant/Year (INR) | Gross Margin | Switching Cost |
|--------------|--------------------------------|-------------|----------------|
| Accept only | 1,50,000 | 60% | Low |
| Accept + Route | 3,00,000 | 65% | Medium |
| Accept + Route + Recover | 6,00,000 | 70% | Medium-High |
| + Reconcile + Bill | 12,00,000 | 72% | High |
| + Risk + Payouts | 20,00,000 | 74% | Very High |
| + Treasury + Capital | 40,00,000+ | 76% | Extremely High |

The platform flywheel: More products adopted = more data = better intelligence = more value = more products adopted.
