# Part XL: Risk Register

## 1. Overview

This risk register identifies, assesses, and plans mitigation for all significant risks facing PAYOS. Each risk is scored on Probability (1-5) and Impact (1-5), with early warning indicators, mitigation strategies, contingency plans, and assigned ownership.

**Scoring:**
- Probability: 1 (Very Low) to 5 (Very High)
- Impact: 1 (Minimal) to 5 (Catastrophic)
- Risk Score: Probability x Impact (1-25)
- Critical: >= 15 | High: 10-14 | Medium: 5-9 | Low: 1-4

---

## 2. Technical Risks

### T1: Provider API Outage

| Attribute | Detail |
|-----------|--------|
| **Risk** | Major payment provider experiences extended outage (>1 hour) |
| **Probability** | 4 (High - providers have outages monthly) |
| **Impact** | 3 (Moderate - routing mitigates but doesn't eliminate) |
| **Risk Score** | 12 (High) |
| **Early Warning** | Provider success rate drops >5%. Health check latency increases. Provider status page shows degradation. |
| **Mitigation** | Multi-provider architecture. Real-time health monitoring. Automatic failover routing. Minimum 3 active providers at all times. |
| **Contingency** | Route 100% to healthy providers. Queue non-urgent operations. Notify affected merchants. Escalate to provider account manager. |
| **Owner** | Engineering Lead |

### T2: Database Failure and Data Corruption

| Attribute | Detail |
|-----------|--------|
| **Risk** | PostgreSQL primary database corruption or extended unavailability |
| **Probability** | 2 (Low - managed service with Multi-AZ) |
| **Impact** | 5 (Catastrophic - all payment processing stops) |
| **Risk Score** | 10 (High) |
| **Early Warning** | Replication lag increasing. Unusual I/O patterns. Checkpoint warnings. Connection pool exhaustion. |
| **Mitigation** | RDS Multi-AZ with synchronous replication. Point-in-time recovery (PITR). Daily backup verification. Read replicas for failover. Regular DR tests. |
| **Contingency** | RDS automatic failover (<2 min). If persistent: promote read replica. If data corruption: PITR to last known good state. Reconcile with providers. |
| **Owner** | Engineering Lead / DevOps |

### T3: Data Corruption (Application Level)

| Attribute | Detail |
|-----------|--------|
| **Risk** | Bug causes incorrect payment states, double charges, or ledger imbalance |
| **Probability** | 3 (Moderate - possible despite testing) |
| **Impact** | 5 (Catastrophic - financial loss, trust destruction) |
| **Risk Score** | 15 (Critical) |
| **Early Warning** | Ledger trial balance fails. Reconciliation mismatches spike. Merchant reports unexpected charges. Automated consistency checks fail. |
| **Mitigation** | Serializable transactions for financial operations. State machine enforcement at DB level. Comprehensive integration tests. Canary deployments. Automated consistency checks every 5 minutes. |
| **Contingency** | Immediate deployment freeze. Identify affected transactions. Reverse incorrect operations. Compensate affected parties. Root cause analysis. Merchant communication within 1 hour. |
| **Owner** | CTO |

### T4: Cyberattack (Breach)

| Attribute | Detail |
|-----------|--------|
| **Risk** | Successful cyberattack leading to data breach or system compromise |
| **Probability** | 3 (Moderate - fintech is high-value target) |
| **Impact** | 5 (Catastrophic - regulatory, reputational, financial) |
| **Risk Score** | 15 (Critical) |
| **Early Warning** | Unusual access patterns. Failed authentication spikes. Unexpected outbound traffic. Security tool alerts. Threat intelligence feeds. |
| **Mitigation** | Defense in depth. Regular pen testing. Bug bounty program. Security training. Incident response plan. Encrypted data at rest and in transit. Zero-trust network. |
| **Contingency** | Invoke incident response plan. Isolate affected systems. Engage forensics firm. Notify affected parties per regulatory timeline. Legal counsel engagement. Regulatory notification. |
| **Owner** | CTO / CISO |

### T5: API Abuse / Rate Limit Bypass

| Attribute | Detail |
|-----------|--------|
| **Risk** | Malicious actor exploits API for card testing, credential stuffing, or resource exhaustion |
| **Probability** | 4 (High - common attack vector for payment APIs) |
| **Impact** | 2 (Low-Moderate - rate limiting contains, but operational overhead) |
| **Risk Score** | 8 (Medium) |
| **Early Warning** | Unusual traffic patterns. High rate of 4xx errors from single source. Velocity alerts triggering frequently. |
| **Mitigation** | Multi-layer rate limiting (Cloudflare + API Gateway + application). CAPTCHA for suspicious patterns. IP reputation scoring. Velocity-based blocking. |
| **Contingency** | Block source IPs. Temporarily increase rate limit strictness. Review for any successful exploitation. Notify affected merchants if their keys were used. |
| **Owner** | Security Engineer |

---

## 3. Financial Risks

### F1: Fraud Losses

| Attribute | Detail |
|-----------|--------|
| **Risk** | Fraudulent transactions processed through PAYOS resulting in chargebacks |
| **Probability** | 3 (Moderate) |
| **Impact** | 3 (Moderate - merchants bear primary chargeback risk, but reputation impact) |
| **Risk Score** | 9 (Medium) |
| **Early Warning** | Chargeback rate increasing. Fraud score distribution shifting. New merchant with unusual patterns. |
| **Mitigation** | Real-time fraud scoring. Velocity checks. Device fingerprinting. Merchant risk tiers. Transaction limits for new merchants. Reserve for high-risk merchants. |
| **Contingency** | Suspend merchant if chargeback rate > 2%. Review fraud rules. Engage fraud investigation. Adjust risk scoring models. |
| **Owner** | Risk/Payments Lead |

### F2: Merchant Default on Chargebacks

| Attribute | Detail |
|-----------|--------|
| **Risk** | Merchant accumulates chargebacks exceeding their balance, defaults on payment |
| **Probability** | 3 (Moderate - especially with new/small merchants) |
| **Impact** | 3 (Moderate - financial loss if reserves insufficient) |
| **Risk Score** | 9 (Medium) |
| **Early Warning** | Merchant chargeback rate rising. Balance declining. Settlement delays. Merchant unresponsive. |
| **Mitigation** | Rolling reserve for high-risk merchants (10-20% held for 90 days). Volume limits tied to risk level. Real-time balance monitoring. Progressive limit increases only with track record. |
| **Contingency** | Freeze merchant payouts. Deduct from reserve. Pursue recovery. Legal action if amounts significant. Write off if unrecoverable. |
| **Owner** | Finance / Risk |

### F3: Provider Settlement Failure

| Attribute | Detail |
|-----------|--------|
| **Risk** | Payment provider fails to settle funds to PAYOS or merchant |
| **Probability** | 2 (Low - regulated entities, but not impossible) |
| **Impact** | 4 (High - significant cash flow impact) |
| **Risk Score** | 8 (Medium) |
| **Early Warning** | Settlement delayed beyond SLA. Provider financial health concerns. Industry news about provider difficulties. |
| **Mitigation** | Diversified provider portfolio. Daily settlement monitoring. Provider financial health tracking. Contractual SLAs with penalties. Reserve for settlement gaps. |
| **Contingency** | Escalate to provider executive team. Invoke contractual remedies. Shift traffic away from provider. Communicate to affected merchants. Legal escalation if unresolved. |
| **Owner** | Finance |

---

## 4. Regulatory Risks

### R1: Incorrect Licensing Classification

| Attribute | Detail |
|-----------|--------|
| **Risk** | RBI determines PAYOS requires PA license when operating as technology provider |
| **Probability** | 2 (Low - if model is carefully structured) |
| **Impact** | 5 (Catastrophic - must cease operations or obtain license with INR 15Cr net worth) |
| **Risk Score** | 10 (High) |
| **Early Warning** | RBI circular clarifying technology providers. Enforcement action against similar companies. Legal counsel advisory. |
| **Mitigation** | Legal opinion from top fintech counsel documenting TSP classification. Operating model designed to avoid fund handling. Regular legal review as model evolves. Maintain relationship with regulatory counsel. |
| **Contingency** | Apply for PA license immediately. Seek interim operating permission. Partner with licensed entity if needed. Restructure business model. Capital raise for net worth requirement. |
| **Owner** | CEO / Legal |

### R2: Non-Compliance with Data Protection (DPDP)

| Attribute | Detail |
|-----------|--------|
| **Risk** | Violation of DPDP Act resulting in penalties (up to INR 250 Cr) |
| **Probability** | 2 (Low - if compliance program is active) |
| **Impact** | 5 (Catastrophic - existential fine levels) |
| **Risk Score** | 10 (High) |
| **Early Warning** | DPDP rules published with stricter requirements than anticipated. Complaint from data principal. Regulator inquiry. Data breach event. |
| **Mitigation** | Privacy-by-design architecture. Data minimization. Encryption everywhere. Consent management. Erasure API. Regular privacy impact assessments. DPO when required. |
| **Contingency** | Engage privacy counsel immediately. Cooperate with regulator. Remediate identified issues. Demonstrate good-faith compliance efforts. |
| **Owner** | Compliance / Legal |

### R3: Data Residency Violations

| Attribute | Detail |
|-----------|--------|
| **Risk** | Payment data stored or processed outside India in violation of localization requirements |
| **Probability** | 1 (Very Low - architecture designed for India-first) |
| **Impact** | 4 (High - regulatory action, forced migration) |
| **Risk Score** | 4 (Low) |
| **Early Warning** | Developer inadvertently using non-India region. Third-party tool processing data outside India. New regulation with stricter localization. |
| **Mitigation** | All primary infrastructure in ap-south-1. Data residency checks in CI/CD. Vendor assessment for data location. Policy prohibiting non-India storage for payment data. |
| **Contingency** | Immediately migrate any non-compliant data. Audit all data flows. Report to regulator if breach discovered. Remediate vendor contracts. |
| **Owner** | CTO / Compliance |

### R4: AML/KYC Failure

| Attribute | Detail |
|-----------|--------|
| **Risk** | Merchant uses PAYOS for money laundering or terrorism financing |
| **Probability** | 2 (Low - with proper controls) |
| **Impact** | 5 (Catastrophic - criminal liability, license revocation) |
| **Risk Score** | 10 (High) |
| **Early Warning** | Unusual transaction patterns. Merchant in high-risk category. Circular transactions. Cash-out patterns. |
| **Mitigation** | Merchant due diligence during onboarding. Transaction monitoring rules. Sanctions screening. Suspicious activity reporting. Regular risk reassessment. |
| **Contingency** | Freeze merchant account. File STR with FIU-IND. Engage legal. Cooperate with law enforcement. Review monitoring rules. |
| **Owner** | Compliance |

---

## 5. Commercial Risks

### C1: Weak Merchant Adoption

| Attribute | Detail |
|-----------|--------|
| **Risk** | Merchants do not perceive sufficient value to adopt PAYOS |
| **Probability** | 3 (Moderate - new category, education required) |
| **Impact** | 4 (High - revenue not materializing) |
| **Risk Score** | 12 (High) |
| **Early Warning** | Pilot conversion rate < 50%. Sales cycle > 3 months. Pipeline not growing. Feature requests not aligning with roadmap. |
| **Mitigation** | Free pilot program (prove value before asking for money). ROI-based selling. Focus on merchants with proven pain (high failure rates). Start with warm introductions. Build case studies quickly. |
| **Contingency** | Adjust ICP. Change pricing (more aggressive free tier). Pivot to different value proposition (cost optimization vs. success rate). Consider embedded model (platform partnerships). |
| **Owner** | CEO / Sales |

### C2: Long Enterprise Sales Cycles

| Attribute | Detail |
|-----------|--------|
| **Risk** | Enterprise sales take 6-12 months, creating cash flow pressure |
| **Probability** | 4 (High - enterprise procurement is slow) |
| **Impact** | 3 (Moderate - delays revenue but doesn't prevent it) |
| **Risk Score** | 12 (High) |
| **Early Warning** | Deals stalling at procurement. Multiple approval layers. Security review taking months. |
| **Mitigation** | Parallel pipeline (don't depend on single deal). SMB/Growth customers for near-term revenue. Land-and-expand strategy. Build relationships before sales cycle. |
| **Contingency** | Focus resources on faster-closing segments. Offer shorter contracts to reduce procurement friction. Partner with systems integrators for enterprise access. |
| **Owner** | Sales Lead |

### C3: Incumbent Response (Provider Competition)

| Attribute | Detail |
|-----------|--------|
| **Risk** | Razorpay, Cashfree, or similar launches competing orchestration product |
| **Probability** | 4 (High - logical extension of their business) |
| **Impact** | 3 (Moderate - incumbents have distribution but conflicts of interest) |
| **Risk Score** | 12 (High) |
| **Early Warning** | Provider launches "multi-provider" or "routing" feature. Provider acquires routing startup. Provider blog posts about orchestration. |
| **Mitigation** | Move fast on product development. Build switching-cost moat (data, custom routing). Position as provider-neutral (incumbent solutions are biased). Focus on features incumbents cannot offer (true multi-provider analytics). |
| **Contingency** | Accelerate differentiation. Double down on independence narrative. Partner with providers who are not competing. Consider open-source strategy for community moat. |
| **Owner** | CEO / Product |

### C4: Provider Dependency

| Attribute | Detail |
|-----------|--------|
| **Risk** | Providers restrict API access, increase fees, or terminate relationship |
| **Probability** | 2 (Low - PAYOS brings them volume) |
| **Impact** | 4 (High - limits service if provider cuts off) |
| **Risk Score** | 8 (Medium) |
| **Early Warning** | Provider changes API terms. Fee increases announced. Relationship cooling. Provider launches competing product. |
| **Mitigation** | Minimum 3 active providers at all times. No single provider > 60% of volume. Contractual commitments on API access. Build relationships at multiple levels. |
| **Contingency** | Rapidly integrate alternative provider. Redistribute traffic. Communicate to merchants. Negotiate or escalate contractually. |
| **Owner** | CEO / Partnerships |

---

## 6. Strategic Risks

### S1: Commoditization of Payment Orchestration

| Attribute | Detail |
|-----------|--------|
| **Risk** | Payment orchestration becomes commoditized; price competition erodes margins |
| **Probability** | 3 (Moderate - likely over 3-5 years) |
| **Impact** | 4 (High - margin compression threatens business model) |
| **Risk Score** | 12 (High) |
| **Early Warning** | New entrants with low pricing. Open-source alternatives gaining traction. Customers pushing hard on price. Features no longer differentiating. |
| **Mitigation** | Build intelligence layer (AI routing) that improves with data. Create financial operations suite (expand value beyond routing). Develop data moat through scale. Focus on outcomes (recovered revenue) not features. |
| **Contingency** | Accelerate financial products roadmap. Increase switching costs through deeper integration. Consider acquisition of complementary products. Platform strategy with marketplace revenue. |
| **Owner** | CEO / Product |

### S2: Open-Source Alternative (Hyperswitch)

| Attribute | Detail |
|-----------|--------|
| **Risk** | Hyperswitch (or similar) captures market with free, self-hosted orchestration |
| **Probability** | 3 (Moderate - Hyperswitch is active and funded) |
| **Impact** | 3 (Moderate - different customer segment, but overlap exists) |
| **Risk Score** | 9 (Medium) |
| **Early Warning** | Hyperswitch production deployments growing. Community activity increasing. Enterprise customers choosing self-hosted. |
| **Mitigation** | Position PAYOS as managed service (no ops burden). Build AI features that require data scale (open-source can't easily replicate). Focus on SMB who don't want to self-host. Superior developer experience and support. |
| **Contingency** | Offer hybrid model (managed + open components). Contribute to open-source community. Differentiate on intelligence and managed service. Consider open-sourcing non-core components. |
| **Owner** | CEO / CTO |

### S3: Platform Disintermediation

| Attribute | Detail |
|-----------|--------|
| **Risk** | Major platform (Shopify, AWS, etc.) builds native payment orchestration |
| **Probability** | 2 (Low-Moderate - possible but complex for platforms) |
| **Impact** | 4 (High - would capture significant market segment) |
| **Risk Score** | 8 (Medium) |
| **Early Warning** | Platform announces payments initiative. Platform acquires payment company. Platform partnership discussions shift tone. |
| **Mitigation** | Be the partner platforms choose (better to embed PAYOS than build). Multi-platform support. Direct merchant relationships (not solely through platforms). Unique AI/intelligence layer that platforms lack. |
| **Contingency** | Pivot to direct merchant-only model. Accelerate enterprise focus. Develop unique capabilities platforms cannot easily replicate. |
| **Owner** | CEO |

### S4: Provider Direct-to-Merchant Bypass

| Attribute | Detail |
|-----------|--------|
| **Risk** | Providers improve to the point where orchestration value proposition weakens |
| **Probability** | 2 (Low - providers have structural limitations for multi-provider view) |
| **Impact** | 3 (Moderate - reduces one value pillar but not all) |
| **Risk Score** | 6 (Medium) |
| **Early Warning** | Provider success rates approaching 99%+. Provider pricing becoming uniform. Merchants reporting "good enough" with single provider. |
| **Mitigation** | Expand value proposition beyond routing: financial operations, reconciliation, analytics, compliance. Build on what single providers cannot offer (cross-provider view, neutral optimization). |
| **Contingency** | Accelerate financial operations platform development. Position as operational layer, not just routing layer. Focus on multi-provider analytics that is impossible with single provider. |
| **Owner** | Product |

---

## 7. Risk Summary Matrix

```
Impact
  5 │    R1,R2    T3,T4,R4
    │
  4 │  R3    C1,S1  F3,S3    C3
    │         C2
  3 │  T5    F1,F2  T1       S2
    │              C4
  2 │        S4           T5
    │
  1 │
    └──────────────────────────────
      1      2      3      4      5
                 Probability

Critical (>=15): T3, T4, R4 (need immediate attention)
High (10-14): T1, T2, R1, R2, C1, C2, C3, S1
Medium (5-9): T5, F1, F2, F3, C4, S2, S3, S4
Low (1-4): R3
```

---

## 8. Risk Review Cadence

| Frequency | Activity | Participants |
|-----------|----------|-------------|
| Weekly | Review critical/high risks, update status | Engineering + Product leads |
| Monthly | Full risk register review, score updates | Leadership team |
| Quarterly | Strategic risk assessment, new risk identification | Board/Advisors |
| Annually | Comprehensive risk assessment, control effectiveness | External advisor |
