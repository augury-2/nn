# PAYOS - Development Phases

## Part VI: Phases 0-6 with Detailed Deliverables & Measurable Exit Criteria

---

## Phase Overview

| Phase | Name | Duration | Team Size | Primary Objective |
|-------|------|----------|-----------|-------------------|
| 0 | Discovery | Months 0-2 | 2-3 (founders) | Validate assumptions, define architecture |
| 1 | Technical Prototype | Months 2-4 | 3-5 | Prove routing works, build foundation |
| 2 | MVP | Months 4-8 | 5-8 | First paying customers, basic orchestration |
| 3 | Pilot | Months 8-14 | 8-12 | Production scale, prove value with data |
| 4 | Intelligence | Months 14-22 | 12-20 | ML routing, expand product surface |
| 5 | Enterprise | Months 22-36 | 20-35 | Enterprise readiness, full platform |
| 6 | Financial Operating System | Months 36+ | 35-60+ | Complete vision, market leadership |

---

## Phase 0: Discovery

**Duration**: Months 0-2 (8 weeks)
**Team**: 2-3 (Co-founders / Founding Engineers)
**Budget**: INR 5-10 lakhs (primarily founder time + tools)

### Objectives

1. Validate that multi-provider merchants exist and feel payment pain
2. Confirm technical feasibility of the orchestration approach
3. Define architectural decisions that will guide Phase 1
4. Identify first 5-10 potential pilot customers
5. Establish relationships with 2-3 payment providers for integration

### Deliverables

**Customer Discovery**:
- [ ] 30+ merchant interviews conducted (targeting SaaS/subscription businesses)
- [ ] Interview transcripts and synthesized findings documented
- [ ] Problem-solution fit hypothesis validated or pivoted
- [ ] 5-10 merchants expressing interest in piloting
- [ ] Letter of intent or commitment from at least 2 merchants

**Technical Architecture**:
- [ ] Architecture Decision Records (ADRs) for: language choice, database, deployment, provider abstraction pattern
- [ ] High-level system architecture diagram
- [ ] API design (OpenAPI spec) for core Accept endpoints
- [ ] Provider adapter interface definition
- [ ] Data model design (ERD for transactions, payments, providers)
- [ ] Security architecture (PCI scope analysis, encryption strategy)

**Competitive Intelligence**:
- [ ] Hands-on evaluation of Juspay, Hyperswitch, Spreedly (sign up, test APIs)
- [ ] Feature comparison matrix (actual, not marketing-based)
- [ ] Differentiation strategy documented

**Business Planning**:
- [ ] Financial model (18-month projections with assumptions)
- [ ] Pricing model draft (tested with interview subjects)
- [ ] Go-to-market plan for Phase 2 launch
- [ ] Fundraising materials (if seeking external capital)

**Provider Relationships**:
- [ ] Test/sandbox accounts with Razorpay, Cashfree, PayU
- [ ] API documentation reviewed for each target provider
- [ ] Integration complexity estimated for each provider
- [ ] Provider partnership conversations initiated

### Measurable Exit Criteria

| Criterion | Measurement | Threshold |
|-----------|-------------|-----------|
| Customer interviews completed | Count | >= 30 |
| Merchants expressing pilot interest | Signed LOI or written commitment | >= 3 |
| Architecture decisions documented | ADR count | >= 8 |
| API specification completeness | Endpoints defined | >= 15 core endpoints |
| Provider sandbox access | Active test accounts | >= 3 providers |
| Competitive evaluation | Products tested hands-on | >= 3 competitors |
| Financial model | Scenarios modeled | >= 3 (conservative, moderate, optimistic) |
| Go/No-Go decision | Explicit pass/fail criteria met | All critical assumptions validated |

### Go/No-Go Decision

**PROCEED to Phase 1 if**:
- At least 3 merchants have confirmed willingness to pilot
- Technical feasibility confirmed (no showstopper in provider APIs)
- Clear differentiation vs. Juspay/Hyperswitch identified
- At least 1 co-founder has payment industry experience or advisor

**PIVOT/STOP if**:
- Merchants do not feel payment pain (problem not validated)
- Technical showstoppers discovered (provider API limitations)
- No differentiation possible vs. existing solutions
- Business model fundamentally unworkable

---

## Phase 1: Technical Prototype

**Duration**: Months 2-4 (8 weeks)
**Team**: 3-5 (1-2 founding engineers + 1-2 backend engineers + 1 frontend)
**Budget**: INR 15-30 lakhs (salaries + infrastructure)

### Objectives

1. Build working prototype that routes payments across 2 providers
2. Prove transaction reliability (no lost payments, correct state management)
3. Demonstrate routing decision capability (even if rules-based)
4. Build internal tooling for monitoring and debugging
5. Establish development practices (CI/CD, testing, code review)

### Deliverables

**Core Infrastructure**:
- [ ] Go service scaffolding (clean architecture, dependency injection)
- [ ] PostgreSQL schema for payments, transactions, providers, merchants
- [ ] Redis integration for caching, idempotency, rate limiting
- [ ] Event sourcing for payment state machine
- [ ] Docker Compose for local development
- [ ] CI/CD pipeline (GitHub Actions: lint, test, build, deploy to staging)

**Provider Integration**:
- [ ] Provider adapter interface (standardized for all providers)
- [ ] Razorpay adapter (card + UPI + net banking)
- [ ] Cashfree adapter (card + UPI)
- [ ] Unified error code mapping (provider errors -> PAYOS error taxonomy)
- [ ] Webhook handling (receive and normalize provider callbacks)

**Payment Flow**:
- [ ] Create payment (single attempt, single provider)
- [ ] Payment status tracking (state machine: created -> processing -> authorized -> captured/failed)
- [ ] Refund initiation and tracking
- [ ] Idempotency handling (duplicate request protection)
- [ ] Basic retry logic (single-provider retry on transient failures)
- [ ] Webhook delivery to merchant (at-least-once, signature verification)

**Routing (Basic)**:
- [ ] Provider selection by priority (merchant-configured)
- [ ] Fallback to second provider on failure
- [ ] Provider health check (basic ping/last-success monitoring)
- [ ] Routing decision logging (full context recorded)

**Internal Tooling**:
- [ ] Admin dashboard (transaction list, search, status)
- [ ] Provider health monitoring page
- [ ] Transaction detail view (full lifecycle with provider interactions)
- [ ] Log aggregation (structured logging, searchable)

**Testing**:
- [ ] Unit tests for payment state machine (100% coverage)
- [ ] Unit tests for provider adapters (mock responses)
- [ ] Integration tests (Docker Compose with real services)
- [ ] End-to-end test (create payment -> provider mock -> webhook)
- [ ] Load test baseline (100 tx/second target)

### Measurable Exit Criteria

| Criterion | Measurement | Threshold |
|-----------|-------------|-----------|
| Payment success rate (test) | Successful payments / total attempts (sandbox) | >= 95% |
| Provider adapters functional | End-to-end payment on each provider (sandbox) | 2 providers |
| Fallback routing working | Failed on primary, succeeded on fallback | Demonstrated |
| Latency (routing decision) | p95 routing decision time | < 30ms |
| Latency (end-to-end) | p95 total payment time (excluding provider) | < 200ms |
| Test coverage (core) | Line coverage for payment state machine | >= 90% |
| Load capacity | Sustained transactions/second | >= 100 tx/s |
| Zero payment loss | Lost or double-charged payments | 0 |
| CI/CD pipeline | All stages passing | Green for 7 consecutive days |
| Documentation | API docs, architecture docs, onboarding guide | Complete |

### Technical Validation Criteria

- [ ] Payment state machine handles ALL edge cases (timeout, partial capture, void after capture attempt, refund of refund)
- [ ] Idempotency proven (same request sent 100x results in exactly 1 payment)
- [ ] Webhook delivery guaranteed (at-least-once with deduplication on merchant side)
- [ ] Provider failure handled gracefully (circuit breaker trips, fallback activates)
- [ ] Database schema supports multi-tenancy, audit trail, and future scaling

---

## Phase 2: MVP

**Duration**: Months 4-8 (16 weeks)
**Team**: 5-8 (3-4 backend, 1 frontend, 1 DevOps, 1 product/founder)
**Budget**: INR 40-80 lakhs (salaries + infrastructure + compliance)

### Objectives

1. Launch product with first paying customers (3-5 merchants)
2. Process real money through the platform
3. Achieve PCI DSS compliance (or PCI-adjacent security posture)
4. Build merchant-facing dashboard
5. Implement basic intelligent routing (weighted performance)
6. Begin recovery capability

### Deliverables

**Production Infrastructure**:
- [ ] Production deployment (AWS: EKS or ECS, RDS PostgreSQL, ElastiCache Redis)
- [ ] Production-grade security (TLS everywhere, secrets management, access controls)
- [ ] Monitoring and alerting (Prometheus, Grafana, PagerDuty)
- [ ] Logging pipeline (ELK or CloudWatch, structured, searchable)
- [ ] Backup and disaster recovery (automated DB backups, multi-AZ)
- [ ] PCI DSS SAQ-D or Level 2 compliance (or clear path with evidence)

**Additional Providers**:
- [ ] PayU adapter (card + UPI + net banking)
- [ ] Stripe adapter (international cards)
- [ ] Total: 4 providers live in production
- [ ] All Indian payment methods supported (card, UPI, net banking, wallets)

**Merchant Dashboard (Frontend)**:
- [ ] Authentication (email/password, 2FA)
- [ ] Transaction list with search, filter, export
- [ ] Transaction detail with full lifecycle
- [ ] Analytics overview (success rate, volume, revenue charts)
- [ ] Provider performance comparison
- [ ] Settings (API keys, webhooks, routing rules)
- [ ] Integration documentation (interactive API docs)

**Intelligent Routing (Phase 2)**:
- [ ] Weighted routing based on historical success rate
- [ ] Recency-weighted performance scores (last 24h > last 7d > last 30d)
- [ ] Provider cost factoring in routing decisions
- [ ] A/B testing framework (split traffic between routing strategies)
- [ ] Routing analytics (decisions logged, outcomes tracked)

**Recovery (Basic)**:
- [ ] Failure reason classification (soft decline, hard decline, timeout, error)
- [ ] Automatic retry on transient failures (same provider)
- [ ] Cross-provider retry on provider-specific failures
- [ ] Configurable retry timing (immediate, 1h, 6h, 24h)
- [ ] Recovery reporting (recovered count, revenue recovered)

**Onboarding & Documentation**:
- [ ] Self-serve merchant onboarding (sign up, add provider credentials, get API keys)
- [ ] Integration guide (step-by-step with code samples in 3 languages)
- [ ] SDK (JavaScript, Python, Go) for common operations
- [ ] Webhook testing tool (send test events)
- [ ] Sandbox mode (test without real money)

### Measurable Exit Criteria

| Criterion | Measurement | Threshold |
|-----------|-------------|-----------|
| Live merchants | Paying customers processing real transactions | >= 3 |
| Monthly transaction volume | Total transactions across all merchants | >= 10,000 |
| Monthly TPV | Total payment volume processed | >= INR 50 lakhs |
| Authorization rate improvement | A/B test result vs. merchant's previous setup | >= +1% demonstrated |
| Recovery rate | Failed payments recovered / total recoverable failures | >= 20% |
| System uptime | Production availability | >= 99.9% for 30 days |
| Latency (API p95) | End-to-end API response time | < 500ms |
| Zero payment loss | Lost or double-charged payments (production) | 0 |
| Merchant satisfaction | NPS or satisfaction survey | >= 7/10 |
| Revenue | Monthly recurring revenue | >= INR 1 lakh |
| Security audit | External security assessment | No critical findings |

---

## Phase 3: Pilot

**Duration**: Months 8-14 (24 weeks)
**Team**: 8-12 (4-5 backend, 2 frontend, 1-2 DevOps, 1 data, 1 product, 1 growth)
**Budget**: INR 1-2 crore (salaries + infrastructure + sales + compliance)

### Objectives

1. Scale to 20-50 merchants with meaningful transaction volume
2. Prove the business model works (unit economics positive)
3. Generate sufficient data for ML model training
4. Build reconciliation product (key expansion)
5. Achieve measurable, publishable authorization rate improvements
6. Establish brand presence in Indian payments ecosystem

### Deliverables

**Scale & Reliability**:
- [ ] Handle 1000+ transactions/second sustained
- [ ] Multi-AZ production deployment with auto-scaling
- [ ] Zero-downtime deployments
- [ ] Incident response procedures documented and tested
- [ ] 99.95% uptime achieved and maintained for 3 months
- [ ] SOC 2 Type I audit initiated

**Reconciliation Product Launch**:
- [ ] Settlement file ingestion from 4+ providers (automated)
- [ ] Transaction matching engine (3-way: PAYOS vs. provider vs. bank)
- [ ] Discrepancy detection and auto-resolution for common patterns
- [ ] Manual resolution workflow for exceptions
- [ ] Reconciliation dashboard for finance teams
- [ ] Accounting system export (Tally, Zoho Books, QuickBooks)
- [ ] 3+ merchants using reconciliation in production

**ML Routing Preparation**:
- [ ] Feature store implementation (real-time + batch)
- [ ] Data pipeline for model training (labeled outcomes, features)
- [ ] First logistic regression model trained and evaluated offline
- [ ] Shadow mode deployment (model runs but does not route)
- [ ] A/B testing infrastructure refined (statistical rigor)
- [ ] 500,000+ labeled transactions in training dataset

**Additional Products**:
- [ ] Basic subscription billing (plan management, recurring charges)
- [ ] Dunning automation (configurable retry schedules for recurring)
- [ ] Payment analytics API (merchants can query their payment data)

**Growth & Sales**:
- [ ] 20-50 active merchants
- [ ] Monthly TPV >= INR 5 crore
- [ ] 3-5 published case studies with quantified results
- [ ] Integration with 2+ e-commerce platforms (Shopify India, WooCommerce)
- [ ] Developer community presence (blog posts, open-source samples, meetups)

### Measurable Exit Criteria

| Criterion | Measurement | Threshold |
|-----------|-------------|-----------|
| Active merchants | Merchants processing >= 100 tx/month | >= 20 |
| Monthly TPV | Total payment volume | >= INR 5 crore |
| Monthly transactions | Total transaction count | >= 100,000 |
| Authorization rate improvement (A/B) | Weighted routing vs. single provider | >= +2% (statistically significant) |
| Recovery rate | Recovered / recoverable | >= 30% |
| Reconciliation match rate | Auto-matched / total | >= 95% |
| Unit economics | Gross margin per merchant | Positive for 80%+ of merchants |
| Monthly revenue | Total MRR | >= INR 5 lakhs |
| System reliability | Uptime over rolling 90 days | >= 99.95% |
| Throughput capacity | Proven sustained tx/second | >= 1,000 |
| Training data | Labeled transactions for ML | >= 500,000 |
| Net Revenue Retention | Month-over-month for cohort | >= 110% |
| Customer churn | Monthly merchant churn | < 5% |

---

## Phase 4: Intelligence

**Duration**: Months 14-22 (32 weeks)
**Team**: 12-20 (5-6 backend, 2-3 frontend, 2 DevOps, 2-3 data/ML, 2 product, 2-3 sales/success)
**Budget**: INR 3-6 crore (salaries + infrastructure + ML compute + sales)

### Objectives

1. Deploy ML-based routing in production (the core differentiator)
2. Prove ML routing outperforms statistical baseline (A/B validated)
3. Launch risk/fraud product
4. Expand to marketplace segment (secondary ICP)
5. Reach INR 50 crore monthly TPV
6. Build toward Series A metrics

### Deliverables

**ML Routing (Production)**:
- [ ] Gradient boosting model trained and validated on production data
- [ ] Feature store serving real-time features at <5ms latency
- [ ] Model serving infrastructure (sub-10ms inference)
- [ ] A/B testing showing ML routing outperforms weighted baseline by >= 2%
- [ ] Thompson Sampling exploration overlay (5-10% traffic)
- [ ] Cascade optimizer (primary + fallback sequence optimization)
- [ ] Model monitoring and auto-fallback on degradation
- [ ] Model retraining pipeline (automated, daily)
- [ ] Merchant-facing routing insights dashboard

**Risk Product Launch**:
- [ ] Real-time risk scoring engine (<100ms)
- [ ] Device fingerprinting integration
- [ ] Rules engine (velocity, lists, patterns)
- [ ] ML fraud model (trained on platform fraud data)
- [ ] Review queue interface
- [ ] Basic chargeback management
- [ ] 5+ merchants using risk product

**Marketplace Support**:
- [ ] Split payment configuration
- [ ] Multi-party settlement tracking
- [ ] Seller/beneficiary management
- [ ] Marketplace-specific reconciliation
- [ ] 3+ marketplace customers onboarded

**Recovery Enhancement**:
- [ ] ML-optimized retry timing (predict best time to retry)
- [ ] Cross-provider recovery with intelligent provider selection
- [ ] Customer communication automation (payment update requests)
- [ ] Recovery rate >40% demonstrated

**Platform Maturity**:
- [ ] SOC 2 Type II certification obtained
- [ ] PCI DSS Level 1 certification (or clear path for Phase 5)
- [ ] Enterprise features (SSO, RBAC, audit logs, custom SLAs)
- [ ] Multi-region deployment (Mumbai + secondary)
- [ ] API versioning and deprecation policy
- [ ] Formal SLA documentation and monitoring

### Measurable Exit Criteria

| Criterion | Measurement | Threshold |
|-----------|-------------|-----------|
| Monthly TPV | Total payment volume | >= INR 50 crore |
| Active merchants | Processing regularly | >= 50 |
| ML routing improvement | A/B test vs. statistical baseline | >= +2% auth rate (p < 0.05) |
| ML routing improvement vs. no routing | A/B test vs. merchant's single-provider | >= +4% auth rate |
| Recovery rate | Recovered / recoverable | >= 40% |
| Monthly revenue (MRR) | All products combined | >= INR 25 lakhs |
| Risk product adoption | Merchants using Risk | >= 5 |
| Marketplace customers | Marketplace merchants live | >= 3 |
| Model inference latency | p95 routing decision | < 15ms |
| Platform reliability | 90-day rolling uptime | >= 99.99% |
| Gross margin | Revenue - COGS / Revenue | >= 65% |
| ARR run rate | Annualized monthly revenue | >= INR 3 crore |
| SOC 2 Type II | Certification | Obtained |

---

## Phase 5: Enterprise

**Duration**: Months 22-36 (56 weeks)
**Team**: 20-35 (8-10 backend, 3-4 frontend, 3 DevOps/platform, 3-4 data/ML, 2-3 product, 5-8 sales/success/solutions)
**Budget**: INR 10-20 crore (salaries + infrastructure + enterprise sales + compliance)

### Objectives

1. Enterprise readiness (support large merchants with custom requirements)
2. Launch Payouts and Treasury products
3. International expansion (SEA, Middle East, or global merchants with India operations)
4. Achieve INR 500 crore monthly TPV
5. Build toward Series B metrics or profitability
6. Establish PAYOS as a recognized brand in Indian fintech

### Deliverables

**Payouts Product**:
- [ ] Multi-method disbursement (bank transfer, UPI, wallet)
- [ ] Beneficiary management with KYC verification
- [ ] Split calculation engine (configurable rules)
- [ ] Batch payouts (1000+ in single batch)
- [ ] Scheduled payouts (daily, weekly, custom)
- [ ] Payout reconciliation (match disbursements to collections)
- [ ] 10+ merchants using payouts

**Treasury Product (Basic)**:
- [ ] Cash flow forecasting (7-day, 30-day predictions)
- [ ] Settlement calendar (expected inflows by provider)
- [ ] Net position tracking (inflows - outflows - reserves)
- [ ] Basic sweep recommendations
- [ ] Cash flow alerts (threshold-based)
- [ ] 5+ merchants using treasury features

**Enterprise Features**:
- [ ] Custom SLA agreements with monitoring and reporting
- [ ] Dedicated support tier (< 1 hour response time)
- [ ] Custom provider integrations (enterprise-specific providers)
- [ ] White-label option (PAYOS powers merchant's own payment page)
- [ ] Multi-entity support (multiple businesses under one account)
- [ ] Advanced RBAC (granular permissions)
- [ ] Compliance reporting (PCI, SOC 2, RBI)
- [ ] Enterprise onboarding program (dedicated solutions architect)

**International Expansion**:
- [ ] Multi-currency processing (10+ currencies)
- [ ] International provider integrations (2-3 new providers)
- [ ] Cross-border routing optimization
- [ ] Currency conversion and settlement
- [ ] Compliance for target geographies (PSD2, MAS, DFSA as applicable)

**Platform Scale**:
- [ ] 5,000+ tx/second sustained capacity
- [ ] Multi-region active-active (India primary + 1 international region)
- [ ] Advanced observability (distributed tracing, custom metrics, anomaly detection)
- [ ] Chaos engineering (regular resilience testing)
- [ ] Zero-downtime database migrations
- [ ] API gateway with rate limiting, versioning, deprecation

**Advanced ML**:
- [ ] Self-retraining models (automated pipeline, no human in loop)
- [ ] Provider-specific sub-models (specialized optimization per provider)
- [ ] Cross-merchant intelligence (anonymized benchmark data)
- [ ] Predictive analytics (forecast payment trends, seasonal patterns)
- [ ] Anomaly detection (automated alerting on unusual patterns)

### Measurable Exit Criteria

| Criterion | Measurement | Threshold |
|-----------|-------------|-----------|
| Monthly TPV | Total payment volume | >= INR 500 crore |
| Active merchants | Processing regularly | >= 150 |
| Enterprise merchants (>INR 10 crore TPV/mo) | Large accounts | >= 10 |
| ML routing improvement | vs. statistical baseline | >= +3% auth rate (sustained) |
| Recovery rate | Recovered / recoverable | >= 50% |
| Monthly revenue (MRR) | All products | >= INR 1 crore |
| ARR | Annualized | >= INR 12 crore |
| Payout volume | Monthly payout TPV | >= INR 50 crore |
| Gross margin | Platform-wide | >= 70% |
| Net Revenue Retention | Annual NRR | >= 130% |
| International revenue | % from non-India | >= 10% |
| Throughput | Sustained tx/second | >= 5,000 |
| Reliability | Rolling 365-day uptime | >= 99.99% |
| PCI DSS Level 1 | Certification | Obtained |
| Team size | Full-time employees | 25-35 |

---

## Phase 6: Financial Operating System

**Duration**: Months 36+ (ongoing)
**Team**: 35-60+ (scaling across all functions)
**Budget**: INR 30-50 crore+ annually (or revenue-funded)

### Objectives

1. Launch Capital product (revenue-based financing for merchants)
2. Achieve full financial operating system vision
3. Market leadership position in Indian payment orchestration
4. INR 5,000 crore+ monthly TPV
5. Path to IPO or strategic outcome
6. Expand to 3+ international markets

### Deliverables

**Capital Product**:
- [ ] NBFC partnership (or own license application)
- [ ] Automated underwriting engine (based on PAYOS payment data)
- [ ] Revenue-based advance product (offer, accept, disburse, collect)
- [ ] Repayment automation (deduct from daily settlements)
- [ ] Credit risk models (trained on payment data + bureau data)
- [ ] Portfolio management and reporting
- [ ] Regulatory compliance (RBI digital lending guidelines)
- [ ] INR 10+ crore deployed in first 12 months

**Treasury Enhancement**:
- [ ] Automated fund sweep (API integration with banking partners)
- [ ] Yield optimization (liquid funds, FDs, overnight sweep)
- [ ] Multi-bank cash position visibility
- [ ] Cash flow AI (predictive, prescriptive recommendations)
- [ ] Working capital optimization

**Platform Leadership**:
- [ ] 500+ active merchants
- [ ] INR 5,000+ crore monthly TPV
- [ ] Recognized brand in Indian fintech (awards, press, conference presence)
- [ ] 15+ provider integrations
- [ ] Comprehensive India payment method coverage (including BBPS, NACH, e-mandate)
- [ ] Real-time settlement capabilities
- [ ] Open Banking integrations (Account Aggregator ecosystem in India)

**Advanced Intelligence**:
- [ ] Evaluate and potentially deploy deep RL for routing
- [ ] Industry benchmark product (anonymized cross-merchant insights)
- [ ] Predictive payment failure (predict and prevent before customer attempts)
- [ ] Merchant health scoring (identify at-risk merchants for customer success)
- [ ] Natural language querying of payment data ("why did our success rate drop yesterday?")

**Ecosystem**:
- [ ] Partner marketplace (third-party apps built on PAYOS platform)
- [ ] Public API for payment data analytics
- [ ] Integration with major Indian ERP/accounting systems
- [ ] PAYOS Developer Conference (annual)
- [ ] Open-source contributions (libraries, tools, standards)

### Measurable Exit Criteria (IPO/Strategic Readiness)

| Criterion | Measurement | Threshold |
|-----------|-------------|-----------|
| Monthly TPV | Total payment volume | >= INR 5,000 crore |
| Active merchants | All tiers | >= 500 |
| ARR | Annual recurring revenue | >= INR 50 crore |
| Capital deployed | Cumulative advances | >= INR 50 crore |
| Revenue growth | Year-over-year | >= 80% |
| Gross margin | Platform-wide | >= 75% |
| NRR | Annual | >= 140% |
| International markets | Countries with >10 merchants | >= 3 |
| Team | Full-time employees | >= 50 |
| Valuation markers | Revenue multiple at stage | 15-30x ARR |
| Profitability path | Months to break-even | Clear and achievable |

---

## Phase Transition Decision Framework

### At Each Phase Boundary, Evaluate:

1. **Exit Criteria Met?** All criteria in the table must be met (not "most")
2. **Team Readiness?** Do we have the people needed for next phase?
3. **Capital Sufficiency?** Is there 18+ months of runway for next phase?
4. **Market Signal?** Is customer demand pulling us forward?
5. **Technical Debt?** Is the codebase ready for next-phase scale?

### Common Failure Modes by Phase

| Phase | Common Failure | Mitigation |
|-------|---------------|------------|
| 0->1 | Premature building without validation | Force 30 interviews before first line of code |
| 1->2 | Over-engineering prototype | Timebox ruthlessly, ship imperfect |
| 2->3 | First customer success does not generalize | Diversify early customers across sub-segments |
| 3->4 | Insufficient data for ML | Focus on volume growth; delay ML until data threshold met |
| 4->5 | Enterprise requirements consume all capacity | Protect product development capacity; hire solutions architects |
| 5->6 | Regulatory delays on Capital/Treasury | Start licensing 12-18 months before product launch |

---

## Resource Requirements by Phase

### Engineering Infrastructure

| Phase | Compute (Monthly) | Database | Cache | ML Compute | Estimated Cloud Cost |
|-------|-------------------|----------|-------|------------|---------------------|
| 0 | Local/free tier | Local | Local | None | ~INR 0 |
| 1 | 2 instances (staging) | RDS small | ElastiCache small | None | ~INR 30,000/mo |
| 2 | 4-6 instances (prod + staging) | RDS medium, multi-AZ | ElastiCache medium | None | ~INR 1.5 lakh/mo |
| 3 | 8-12 instances, auto-scaling | RDS large, read replicas | ElastiCache cluster | 1 GPU (training) | ~INR 5 lakh/mo |
| 4 | 15-25 instances, multi-AZ | RDS xlarge, replicas | Redis cluster | 2-4 GPUs | ~INR 12 lakh/mo |
| 5 | 30-50 instances, multi-region | Aurora cluster | Redis cluster, multi-region | 4-8 GPUs | ~INR 30 lakh/mo |
| 6 | 50-100+ instances | Aurora global | Redis global | Dedicated ML cluster | ~INR 50+ lakh/mo |

### Team Composition by Phase

| Role Category | Phase 1 | Phase 2 | Phase 3 | Phase 4 | Phase 5 | Phase 6 |
|---------------|---------|---------|---------|---------|---------|---------|
| Backend Engineering | 2 | 3-4 | 4-5 | 5-6 | 8-10 | 12-15 |
| Frontend Engineering | 1 | 1 | 2 | 2-3 | 3-4 | 5-6 |
| DevOps/Platform | 0 | 1 | 1-2 | 2 | 3 | 4-5 |
| Data/ML | 0 | 0 | 1 | 2-3 | 3-4 | 5-7 |
| Product | 1 | 1 | 1-2 | 2 | 2-3 | 3-4 |
| Sales/GTM | 0 | 0 | 1-2 | 2-3 | 5-8 | 8-12 |
| Operations/Finance | 0 | 0 | 1 | 1-2 | 2-3 | 4-6 |
| Legal/Compliance | 0 | 0 (advisor) | 0 (advisor) | 1 | 2 | 3-4 |
| **Total** | **4-5** | **6-8** | **10-14** | **16-22** | **28-38** | **44-59** |
