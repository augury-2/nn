# Part XLV: Build vs. Buy Analysis

## 1. Decision Framework

For every component, evaluate against:

| Factor | Weight | Description |
|--------|--------|-------------|
| Strategic Importance | 30% | Is this core to our competitive advantage? |
| Customization Need | 20% | Do we need deep customization? |
| Time to Market | 20% | How fast do we need this? |
| Maintenance Burden | 15% | What's the ongoing cost of building? |
| Cost Efficiency | 15% | Total cost over 3 years (build vs. buy) |

**Decision Options:**
- **Build:** Full custom implementation in-house
- **Buy:** Purchase commercial solution (SaaS)
- **Partner:** Deep integration with partner's system
- **Open Source:** Use open-source project, customize as needed
- **Outsource:** Contract development to external team

---

## 2. Component Decisions

### 2.1 Database (PostgreSQL)

| Factor | Score | Reasoning |
|--------|-------|-----------|
| Strategic Importance | Low | Database is infrastructure, not differentiator |
| Customization Need | Medium | Schema is custom; engine is standard |
| Time to Market | Critical | Need immediately |
| Maintenance Burden | High (if self-managed) | |
| Cost Efficiency | Comparable | |

**Decision: Buy (Managed Service - AWS RDS)**

**Reasoning:** PostgreSQL is the right engine (see Architecture doc). Self-managing databases at financial-grade reliability requires dedicated DBA expertise. AWS RDS provides Multi-AZ, automated backups, PITR, and monitoring out of the box. The schema and queries are custom (built), but the engine operation is bought.

**Alternative Considered:** Self-managed on EC2 (rejected: operational burden too high for small team), CockroachDB (rejected: overkill for initial scale, higher cost), Supabase (rejected: less control for financial workloads).

---

### 2.2 Fraud Detection / Risk Scoring

| Factor | Score | Reasoning |
|--------|-------|-----------|
| Strategic Importance | High | Core differentiator for payment success |
| Customization Need | Very High | Must integrate with routing decisions |
| Time to Market | Medium | Can launch with rules, add ML later |
| Maintenance Burden | Medium | Models need retraining |
| Cost Efficiency | Build is cheaper long-term at scale |

**Decision: Build (Phased)**

**Phase 1 (Month 1-3):** Rule-based system (built in-house). Velocity checks, amount thresholds, device signals.

**Phase 2 (Month 6-12):** ML scoring model trained on PAYOS transaction data.

**Phase 3 (Month 12+):** Advanced models with provider-specific fraud patterns.

**Reasoning:** Fraud detection tightly coupled with routing decisions is a key differentiator. Third-party fraud tools (Sift, Forter) are designed for merchant-level fraud, not orchestrator-level routing-aware fraud. Building allows integration of fraud scoring directly into routing decisions.

**Alternative Considered:** Sift ($50K+/year, not routing-aware), Forter (enterprise pricing, same limitation), AWS Fraud Detector (could supplement but not replace).

---

### 2.3 KYC/Identity Verification

| Factor | Score | Reasoning |
|--------|-------|-----------|
| Strategic Importance | Low | Required but not differentiator |
| Customization Need | Low | Standard identity checks |
| Time to Market | Fast needed | Regulatory requirement |
| Maintenance Burden | High (if built) | Regulations change |
| Cost Efficiency | Buy is much cheaper |

**Decision: Buy (Third-Party API)**

**Recommended Providers:** Digio, Signzy, or HyperVerge for India KYC.

**Reasoning:** KYC is a compliance requirement, not a product differentiator. Building in-house requires maintaining connections to PAN, Aadhaar (if applicable), GST APIs, handling regulation changes, and managing false positive rates. Specialized KYC providers have optimized this over years.

**Cost:** INR 5-15 per verification (negligible vs. merchant value).

---

### 2.4 AML Transaction Monitoring

| Factor | Score | Reasoning |
|--------|-------|-----------|
| Strategic Importance | Low | Compliance requirement |
| Customization Need | Medium | Rules specific to payment orchestration |
| Time to Market | Medium | Not Day 1 but needed early |
| Maintenance Burden | Medium | Rules need updating |
| Cost Efficiency | Build rules, buy screening |

**Decision: Build (Rules) + Buy (Screening Lists)**

**Reasoning:** Transaction monitoring rules are specific to payment orchestration patterns (not generic banking). Build custom rules engine. Buy sanctions list screening from ComplyAdvantage, Refinitiv, or similar.

---

### 2.5 Cloud Infrastructure

| Factor | Score | Reasoning |
|--------|-------|-----------|
| Strategic Importance | Medium | Reliability is critical but not unique |
| Customization Need | Medium | Standard infrastructure with specific requirements |
| Time to Market | Critical | Need immediately |
| Maintenance Burden | Very High (if self-managed) | |
| Cost Efficiency | Cloud is clear winner |

**Decision: Buy (AWS Managed Services)**

**Reasoning:** Building own data centers is absurd at this stage. AWS provides India region, PCI-compliant infrastructure, managed services (RDS, ElastiCache, MSK), and scalability. Focus engineering on product, not infrastructure management.

---

### 2.6 Observability (Monitoring, Logging, Tracing)

| Factor | Score | Reasoning |
|--------|-------|-----------|
| Strategic Importance | Low-Medium | Critical for operations but not differentiator |
| Customization Need | Medium | Payment-specific dashboards needed |
| Time to Market | Needed early | |
| Maintenance Burden | Medium | |
| Cost Efficiency | Mix is optimal |

**Decision: Open Source (Prometheus + Grafana + Loki) + Buy (Sentry)**

**Reasoning:** Prometheus/Grafana is industry standard, free, and highly customizable for payment-specific dashboards. Sentry provides superior error tracking with grouping and release correlation that would be expensive to build. OpenTelemetry (open standard) for instrumentation.

**Cost:** Grafana Cloud (~$50/month initially) or self-hosted (free). Sentry ($26/month team plan initially).

---

### 2.7 Identity/Authentication (Internal Users)

| Factor | Score | Reasoning |
|--------|-------|-----------|
| Strategic Importance | Low | Standard functionality |
| Customization Need | Medium | MFA, RBAC, API keys |
| Time to Market | Fast | |
| Maintenance Burden | High (if built from scratch) | |
| Cost Efficiency | Depends on scale |

**Decision: Build (API Key Auth) + Open Source (Dashboard Auth)**

**Reasoning:** API key authentication is simple and tightly coupled with our rate limiting and merchant context. For dashboard auth, use NextAuth.js (open source) with OAuth providers. MFA implementation is straightforward with TOTP libraries.

**Not buying Auth0/Clerk because:** Overkill for B2B dashboard with <1000 users. API key auth is custom regardless.

---

### 2.8 Email/Notifications

| Factor | Score | Reasoning |
|--------|-------|-----------|
| Strategic Importance | Very Low | Commodity service |
| Customization Need | Low | Standard transactional email |
| Time to Market | Immediate | |
| Maintenance Burden | Very High (if self-managed email) | |
| Cost Efficiency | Buy is much cheaper |

**Decision: Buy**

**Email:** AWS SES ($0.10/1000 emails) or Postmark (better deliverability, $10/month)
**SMS:** AWS SNS or Twilio
**Push:** Firebase Cloud Messaging (free)

---

### 2.9 SMS/Communication

**Decision: Buy (AWS SNS / Twilio / Gupshup)**

Commodity service. Never build your own SMS delivery infrastructure.

---

### 2.10 Payment Connectors (Provider Adapters)

| Factor | Score | Reasoning |
|--------|-------|-----------|
| Strategic Importance | Very High | Core product |
| Customization Need | Very High | Must handle every provider's quirks |
| Time to Market | Critical | |
| Maintenance Burden | High | Providers change APIs |
| Cost Efficiency | Must be built |

**Decision: Build**

**Reasoning:** Payment connectors ARE the product. They must handle:
- Provider-specific request/response transformation
- Error normalization
- Webhook format differences
- Idempotency key forwarding
- Timeout and retry behavior per provider
- Version management as providers update APIs

No third-party solution exists for this. Open-source options (Hyperswitch connectors) could be referenced for API documentation but should be implemented independently for quality control.

---

### 2.11 Checkout UI

| Factor | Score | Reasoning |
|--------|-------|-----------|
| Strategic Importance | Medium | Important UX but not core |
| Customization Need | High | Must work with routing decisions |
| Time to Market | Month 2-3 | |
| Maintenance Burden | Medium | |
| Cost Efficiency | Build |

**Decision: Build**

**Reasoning:** Checkout UI must integrate with PAYOS routing decisions (show payment methods based on routing rules, handle redirects, manage 3DS). Provider-hosted elements can be embedded within PAYOS checkout.

---

### 2.12 Ledger / Accounting Engine

| Factor | Score | Reasoning |
|--------|-------|-----------|
| Strategic Importance | High | Core financial operations feature |
| Customization Need | Very High | Payment-specific double-entry |
| Time to Market | Month 2-3 | |
| Maintenance Burden | Medium | Stable once built |
| Cost Efficiency | Build |

**Decision: Build**

**Reasoning:** The ledger is tightly coupled with payment events, reconciliation, and merchant balances. Generic accounting software (Tally, QuickBooks) does not support real-time event-driven double-entry at transaction granularity. Building allows:
- Real-time balance updates on every payment event
- Automatic journal entry creation from payment state changes
- Custom reconciliation logic
- Financial controls integrated with payment flow

**Alternative Considered:** Hledger (open source, too manual), Fragment (interesting but adds dependency), Modern Treasury (API-based ledger, viable but expensive and adds latency).

---

### 2.13 Analytics / BI

| Factor | Score | Reasoning |
|--------|-------|-----------|
| Strategic Importance | Medium-High | AI/insights are differentiator |
| Customization Need | High | Payment-specific analytics |
| Time to Market | Phase 2 | |
| Maintenance Burden | Medium | |
| Cost Efficiency | Mix |

**Decision: Build (Core) + Open Source (ClickHouse) + Buy (Visualization)**

**Reasoning:** Payment analytics queries are highly specific. ClickHouse (open source, self-hosted or cloud) provides the analytical database. Custom aggregation logic built in-house. Grafana for visualization. Merchant-facing analytics built in Next.js dashboard.

---

### 2.14 AI/ML Infrastructure

| Factor | Score | Reasoning |
|--------|-------|-----------|
| Strategic Importance | Very High | Core differentiator |
| Customization Need | Very High | Payment-specific models |
| Time to Market | Phase 2-3 | |
| Maintenance Burden | High | Models need retraining |
| Cost Efficiency | Build + Open Source tools |

**Decision: Build (Models) + Open Source (Infrastructure)**

**Build:** Custom ML models for routing optimization, success prediction, fraud detection.
**Open Source:** scikit-learn, XGBoost for models. MLflow for experiment tracking. Feature store custom-built on Redis + ClickHouse.
**Buy (if needed):** AWS SageMaker for training infrastructure at scale.

---

### 2.15 Security Tools

| Factor | Score | Reasoning |
|--------|-------|-----------|
| Strategic Importance | Medium | Required, not differentiator |
| Customization Need | Low | Standard security tooling |
| Time to Market | Immediate | |
| Maintenance Burden | High (if built) | |
| Cost Efficiency | Buy/Open Source |

**Decision: Buy + Open Source**

| Tool | Choice | Type |
|------|--------|------|
| WAF | Cloudflare | Buy |
| SAST | gosec + semgrep | Open Source |
| Dependency scanning | Snyk (free tier) or Dependabot | Buy/Free |
| Container scanning | Trivy | Open Source |
| Penetration testing | Third-party firm | Outsource |
| Secret scanning | GitLeaks + GitHub | Open Source + Free |
| SIEM/Logging | AWS CloudTrail + custom alerts | Buy |

---

## 3. Decision Summary Table

| Component | Decision | Rationale |
|-----------|----------|-----------|
| Database | Buy (AWS RDS) | Managed reliability, focus on product |
| Fraud/Risk | Build (phased) | Core differentiator, routing-coupled |
| KYC | Buy (Digio/Signzy) | Commodity, compliance |
| AML Monitoring | Build rules + Buy lists | Custom rules, standard screening |
| Cloud | Buy (AWS) | Obviously |
| Observability | Open Source + Buy (Sentry) | Cost-effective, customizable |
| Auth (API) | Build | Core to product, tightly coupled |
| Auth (Dashboard) | Open Source (NextAuth) | Standard, well-maintained |
| Email/SMS | Buy (SES/SNS) | Commodity |
| Payment Connectors | Build | IS the product |
| Checkout UI | Build | Must integrate with routing |
| Ledger | Build | Core financial operations |
| Analytics | Build + Open Source | Payment-specific, differentiator |
| AI/ML | Build + Open Source | Core differentiator |
| Security | Buy + Open Source | Standard tooling, specialized |

---

## 4. Build vs. Buy Decision Tree

```
Is this a core competitive differentiator?
├── YES → Does it require our data to work?
│         ├── YES → BUILD (routing, AI, analytics)
│         └── NO  → Can we buy and integrate quickly?
│                   ├── YES → BUY + customize
│                   └── NO  → BUILD
└── NO  → Is there a good managed service?
          ├── YES → Is it cost-effective at our scale?
          │         ├── YES → BUY (database, email, cloud)
          │         └── NO  → OPEN SOURCE
          └── NO  → Is there good open source?
                    ├── YES → OPEN SOURCE (observability)
                    └── NO  → BUILD (minimal, defer if possible)
```
