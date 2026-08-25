# Parts XXXVII, XXXVIII & XXXIX: Regulatory Roadmap

## 1. India-First Launch: Regulatory Landscape

### 1.1 Corporate Structure

**Recommended Entity:** Private Limited Company under Companies Act, 2013

| Decision | Recommendation | Reasoning |
|----------|---------------|-----------|
| Entity Type | Pvt Ltd (not LLP) | Required for most fintech licenses; investor-friendly |
| Jurisdiction | India (Karnataka/Maharashtra) | Domestic operations, data residency |
| Authorized Capital | INR 25 lakh initially | Sufficient for seed stage; increase later |
| Directors | 2 minimum (founder + independent) | Governance requirement |
| DIN/DSC | Apply immediately | Required for incorporation |

### 1.2 Technology vs. Regulated Activities

**Critical Distinction:** PAYOS must clearly define whether it operates as:

1. **Technology Service Provider (TSP):** Provides routing/orchestration technology to merchants who maintain their own provider relationships. PAYOS does not handle funds.
2. **Payment Aggregator (PA):** Aggregates payments on behalf of merchants, handles funds in a pool account.

| Activity | TSP (Technology Only) | PA (Regulated) |
|----------|----------------------|----------------|
| Route payment to merchant's provider account | Yes | Yes |
| Hold merchant funds in pool account | No | Yes |
| Settle funds to merchants | No | Yes |
| Onboard sub-merchants | No | Yes |
| Accept payments on behalf of merchants | No | Yes |

**PAYOS Initial Approach: Technology Service Provider**

Rationale: In the initial model, PAYOS routes transactions to provider accounts owned by the merchant. The merchant has direct relationships with Razorpay, Cashfree, etc. PAYOS provides the routing intelligence and unified interface. Funds flow directly from provider to merchant without touching PAYOS accounts.

**Note:** This classification requires formal legal determination. The RBI's PA/PG guidelines (March 2020, updated) define activities that constitute payment aggregation. Consult legal counsel to confirm that PAYOS's specific operating model does not trigger PA licensing requirements.

### 1.3 PA/PG Regulatory Considerations

Under the RBI framework (updated guidelines):

| Requirement | Applicability to PAYOS (TSP model) | Notes |
|-------------|-------------------------------------|-------|
| PA License | Likely not required (technology-only) | Legal determination required |
| Net Worth (INR 15 Cr by March 2023) | Not applicable if TSP | PA requirement only |
| Escrow Account | Not applicable if TSP | PA requirement for fund handling |
| KYC of Merchants | Business diligence (not regulatory KYC) | Still needed for risk management |
| Nodal Officer | May be required | For grievance redressal |
| Data Storage in India | Required for payment data | PAYOS stores in ap-south-1 |
| Board-approved IT Policy | Required if handling payment data | Best practice regardless |
| Audit Requirements | Depends on classification | Annual if PA |

**Action:** Engage RBI-experienced legal counsel (Month 1) to:
1. Confirm TSP classification validity
2. Identify any gray areas in the operating model
3. Document the regulatory position formally
4. Prepare for potential regulatory inquiry

### 1.4 Cross-Border Considerations

| Scenario | Regulatory Framework | PAYOS Approach |
|----------|---------------------|----------------|
| Indian merchant, Indian customer | Domestic regulations | Standard routing |
| Indian merchant, foreign customer | FEMA, RBI guidelines on export of services | Route through authorized dealer banks |
| Indian merchant, foreign card | Card scheme rules + RBI | Provider handles compliance |
| Future: Foreign merchant, Indian customer | RBI guidelines on import | Requires further analysis |

### 1.5 KYC/AML Requirements

Even as a TSP, PAYOS should implement merchant due diligence:

| Level | When | Requirements |
|-------|------|-------------|
| **Basic** | All merchants | Business registration, PAN, GST, director identity |
| **Enhanced** | > 10 Cr monthly TPV | Financial statements, bank verification, site visit |
| **Ongoing** | Continuous | Transaction monitoring, suspicious activity reporting |

**Note:** If PAYOS's model evolves toward fund handling, full PMLA (Prevention of Money Laundering Act) compliance with KYC/CDD/EDD becomes mandatory. This requires a legal determination based on the specific operating model.

### 1.6 DPDP (Digital Personal Data Protection) Act 2023

| Requirement | PAYOS Implementation | Status |
|-------------|---------------------|--------|
| Lawful purpose | Payment processing (contractual necessity) | Documented |
| Data minimization | Collect only what's needed for routing | Architecture design |
| Storage limitation | Defined retention per data type | Policy documented |
| Consent management | Merchant obtains consent; PAYOS is processor | Integration docs |
| Data Principal rights | Erasure API, portability, access | API designed |
| Breach notification | 72-hour notification to DPDPA, affected parties | Incident response plan |
| Cross-border transfer | Data stored in India; analytics may be cross-border | Architecture constraint |
| Data Protection Officer | Appointment when threshold met | Planned |
| Significant Data Fiduciary | If >X data principals (threshold TBD by MeitY rules) | Monitor rules publication |

**Note:** The DPDP Act has been enacted but detailed rules from MeitY are pending as of the preparation of this document. Legal counsel should monitor rule publication and advise on specific compliance obligations.

### 1.7 Card Data Handling

| Principle | Implementation |
|-----------|---------------|
| No PAN storage | Provider-hosted fields, tokenization |
| No CVV handling | Direct to provider from customer browser |
| Token storage | Provider-issued tokens only (opaque) |
| PCI DSS scope | SAQ A eligible (all card processing outsourced) |
| Card-on-file | Provider manages tokenization per RBI CoF guidelines |
| Network tokenization | Support RBI-mandated card-on-file tokenization |

### 1.8 Cybersecurity Framework

Based on RBI's Cyber Security Framework for NBFCs/Payment entities (where applicable):

| Requirement | Implementation |
|-------------|---------------|
| Board-approved IT policy | Yes - Security policy documented |
| CISO appointment | CTO doubles initially; dedicated CISO at scale |
| SOC (Security Operations) | Automated monitoring + escalation |
| Vulnerability assessment | Quarterly VA/PT |
| Incident reporting | RBI reporting (if applicable) + CERT-In |
| Data leak prevention | DLP controls on sensitive data |
| Access controls | RBAC + MFA + JIT access |
| Audit trail | Complete audit logging |
| DR/BCP | Documented and tested annually |

### 1.9 PSP (Payment Service Provider) Contracts

| Contract Type | Parties | Key Terms |
|-------------|---------|-----------|
| Provider Agreement | PAYOS <-> Payment Provider | API access, SLA, data handling, liability |
| Merchant Agreement | PAYOS <-> Merchant | Service terms, data processing, liability |
| Sub-processor Agreement | PAYOS <-> Cloud/Tool providers | DPDP compliance, data handling |
| NDA | All parties | Confidentiality of integration details |

---

## 2. Compliance Program

### 2.1 PCI DSS Readiness

**Target:** SAQ A compliance (card-not-present, all processing outsourced)

| Phase | Activities | Timeline |
|-------|-----------|----------|
| **Assessment** | Identify cardholder data flows. Confirm no card data touches PAYOS systems. Document provider PCI compliance. | Month 1-2 |
| **Gap Analysis** | Compare current state to SAQ A requirements. Identify gaps in: network security, access control, monitoring. | Month 3 |
| **Remediation** | Address any gaps. Implement missing controls. Document policies and procedures. | Month 4-5 |
| **Self-Assessment** | Complete SAQ A questionnaire. Internal validation. | Month 6 |
| **Attestation** | Submit AOC (Attestation of Compliance) to card brands (if required by providers). | Month 6 |

**Note:** PCI DSS compliance determination should involve a Qualified Security Assessor (QSA) to validate the scope assessment and SAQ eligibility.

### 2.2 SOC 2 Readiness

**Target:** SOC 2 Type II report within 18 months

| Phase | Activities | Timeline |
|-------|-----------|----------|
| **Readiness Assessment** | Engage SOC 2 advisory firm. Map current controls to Trust Service Criteria. Identify gaps. | Month 4-6 |
| **Policy Development** | Information security policy, acceptable use, incident response, change management, vendor management. | Month 5-7 |
| **Control Implementation** | Implement missing controls. Deploy GRC tool for evidence collection. Train team. | Month 6-10 |
| **Type I Audit** | Point-in-time assessment. Validate controls are designed effectively. | Month 10-12 |
| **Observation Period** | 6-month period of operating controls with evidence collection. | Month 12-18 |
| **Type II Audit** | Period-of-time assessment confirming controls operated effectively. | Month 18 |

### 2.3 ISO 27001 Readiness

**Target:** ISO 27001:2022 certification within 24 months

| Phase | Activities | Timeline |
|-------|-----------|----------|
| **ISMS Scoping** | Define scope (payment orchestration platform and supporting infrastructure). | Month 6 |
| **Risk Assessment** | Asset inventory, threat identification, risk evaluation, risk treatment plan. | Month 7-9 |
| **Control Selection** | Select Annex A controls. Document Statement of Applicability. | Month 9-10 |
| **Implementation** | Implement selected controls. Document procedures. Conduct training. | Month 10-16 |
| **Internal Audit** | Independent internal audit of ISMS. Management review. | Month 17-18 |
| **Certification Audit** | Stage 1 (documentation review) + Stage 2 (implementation verification). | Month 20-22 |

### 2.4 DPDP Compliance Program

| Activity | Timeline | Owner |
|----------|----------|-------|
| Data mapping (what data, where stored, how processed) | Month 1-2 | Engineering |
| Privacy policy and consent mechanisms | Month 2 | Legal |
| Data retention policy implementation | Month 3 | Engineering |
| Data Principal rights API (access, erasure, portability) | Month 4-5 | Engineering |
| Breach response plan | Month 2 | Security |
| Vendor data processing agreements | Month 3 | Legal |
| Privacy impact assessment process | Month 4 | Compliance |
| DPO appointment (when threshold met) | As required | Leadership |
| Cross-border transfer mechanisms | Month 6 | Legal |

### 2.5 KYC/AML Program (Risk-Based)

Even without PA license requirements, merchant due diligence is essential:

| Component | Implementation |
|-----------|---------------|
| Merchant onboarding verification | Business registration, PAN, GST, director KYC |
| Sanctions screening | Screen merchants against OFAC, UN, EU sanctions lists |
| Transaction monitoring | Rule-based monitoring for suspicious patterns |
| Suspicious activity reporting | Process for reporting to FIU-IND (if required) |
| Record keeping | 5-year retention of KYC records |
| Training | Annual AML training for relevant staff |

### 2.6 Vendor Risk Management

| Vendor Category | Due Diligence | Review Frequency |
|----------------|---------------|------------------|
| Cloud (AWS) | SOC 2 report review, BAA, data processing agreement | Annual |
| Payment Providers | PCI DSS AOC, security assessment, SLA review | Annual |
| SaaS Tools (monitoring) | Security questionnaire, DPA | Annual |
| Sub-processors | DPA, security review, DPDP compliance | Annual |
| Open Source | License audit, vulnerability monitoring | Continuous |

### 2.7 Security Audit Program

| Audit Type | Frequency | Scope | Provider |
|-----------|-----------|-------|----------|
| Vulnerability Assessment | Monthly | All external-facing systems | Automated (Qualys/Tenable) |
| Penetration Testing | Quarterly | Application + Infrastructure | Third-party security firm |
| Code Security Review | Every release | Changed code | Automated (SAST) + manual (critical) |
| Cloud Configuration | Weekly | AWS account security | Automated (ScoutSuite/Prowler) |
| Access Review | Quarterly | All system access | Internal |
| Incident Response Drill | Semi-annual | Full incident simulation | Internal + external |

### 2.8 BCP/DR Program

| Component | Requirement | Testing |
|-----------|-------------|---------|
| Business Continuity Plan | Documented plan for all critical processes | Annual review |
| Disaster Recovery | Documented recovery procedures for all systems | Semi-annual failover test |
| RTO/RPO | Defined per system tier (see Reliability Engineering doc) | Verified during DR tests |
| Communication Plan | Escalation matrix, customer notification templates | Reviewed quarterly |
| Alternative Processing | DR region capable of full payment processing | Tested semi-annually |
| Data Backup | Automated, encrypted, tested restores | Monthly restore test |

---

## 3. Financial Controls

### 3.1 Segregation of Duties

| Function | Initiate | Approve | Execute | Reconcile |
|----------|----------|---------|---------|-----------|
| Merchant Onboarding | Sales | Compliance | Engineering | Operations |
| Routing Rule Changes | Payments Ops | Engineering Lead | System | Payments Ops |
| Refund Processing | Merchant/Support | Auto (<threshold) / Finance | System | Finance |
| Settlement | System | Finance | System | Finance |
| Provider Credential Update | Engineering | Security Lead | System | Security |
| Manual Ledger Entry | Finance | CFO | System | Audit |
| Data Access (Production) | Engineer | Engineering Lead + Security | System | Audit |
| Vendor Payment | Finance | CFO | Finance | External Audit |

### 3.2 Approval Matrix

| Action | < INR 10K | INR 10K-1L | INR 1L-10L | > INR 10L |
|--------|-----------|-----------|-----------|----------|
| Refund | Auto-approve | Support Lead | Finance Manager | CFO |
| Payout | Auto (scheduled) | Finance | Finance Manager | CFO |
| Credit Adjustment | Finance | Finance Manager | CFO | CFO + Board |
| Vendor Expense | Team Lead | Department Head | CFO | CFO + Board |
| Infrastructure Change | Engineer | Eng Lead | CTO | CTO + CEO |

### 3.3 Reconciliation Controls

| Reconciliation Type | Frequency | Tolerance | Escalation |
|--------------------|-----------|-----------|------------|
| Provider Settlement vs PAYOS Records | Daily | INR 0 (exact match) | Immediate alert on mismatch |
| Bank Statement vs Ledger | Daily | INR 0 | Finance team same-day |
| Merchant Balance vs Calculated | Daily | INR 0 | System alert, auto-investigation |
| Platform Revenue vs Invoiced | Monthly | < 0.1% | Finance review |
| Tax Collected vs Payable | Monthly | INR 0 | Finance/Tax team |

### 3.4 Transaction Monitoring

| Rule | Threshold | Action |
|------|-----------|--------|
| Single transaction amount | > INR 10 lakh | Flag for review |
| Daily volume per merchant | > 3x average | Alert + review |
| Refund rate | > 10% of volume | Alert + merchant review |
| Chargeback rate | > 1% | Merchant warning; > 2% suspension |
| Velocity (same card) | > 5 attempts in 10 min | Block + alert |
| Cross-merchant velocity | Same card at 3+ merchants in 1 hour | Fraud team alert |
| Settlement discrepancy | Any non-zero | Immediate investigation |

### 3.5 Merchant Balance Controls

| Control | Description |
|---------|-------------|
| Real-time balance tracking | Balance updated atomically with every transaction |
| Negative balance prevention | System prevents balance going negative (except authorized overdraft) |
| Reserve management | Risk-based reserve held for high-risk merchants |
| Payout approval | Automated within limits, manual above threshold |
| Balance reconciliation | Daily automated reconciliation with provider settlements |
| Hold mechanism | Ability to hold merchant balance on compliance/fraud trigger |

### 3.6 Refund Approval Controls

| Control | Implementation |
|---------|---------------|
| Amount validation | Refund cannot exceed original payment |
| Cumulative check | Total refunds cannot exceed payment amount |
| Time limit | Refunds after 180 days require Finance approval |
| Velocity limit | Max 3 refunds per payment; more requires review |
| Merchant balance check | Refund only if merchant has sufficient balance |
| Dual approval | Refunds > INR 1L require two approvals |

### 3.7 Payout Controls

| Control | Implementation |
|---------|---------------|
| Verified bank account | Payouts only to verified merchant bank accounts |
| Bank change cooling period | 48-hour cooling period after bank account change |
| Amount limits | Daily/weekly payout limits per merchant |
| Automated scheduling | Payouts on defined schedule (T+2, T+3) |
| Manual payout approval | On-demand payouts require Finance approval |
| Reconciliation | Every payout reconciled with bank statement |

### 3.8 Ledger Controls

| Control | Implementation |
|---------|---------------|
| Double-entry enforcement | Every entry must balance (DB constraint) |
| Immutability | No UPDATE/DELETE on journal entries (DB trigger) |
| Sequential numbering | Gap-free entry numbers for audit |
| Trial balance | Automated daily trial balance verification |
| Period close | Monthly period close with snapshot |
| Correction procedure | Only through reversing entries (documented, approved) |

### 3.9 Audit Trail Requirements

| Data | Retention | Immutability | Access |
|------|-----------|-------------|--------|
| Financial transactions | 10 years | Immutable | Finance + Audit |
| State changes | 8 years | Immutable | Engineering + Audit |
| Access logs | 7 years | Immutable | Security + Audit |
| Configuration changes | 5 years | Immutable | Engineering + Audit |
| User actions | 5 years | Immutable | All authorized |

### 3.10 Access Governance

| Principle | Implementation |
|-----------|---------------|
| Least privilege | Default deny, explicit grants |
| Role-based | Defined roles with specific permissions |
| Time-bound | Elevated access expires automatically |
| Logged | All access logged and monitored |
| Reviewed | Quarterly access review |
| Revocable | Immediate access revocation on termination |

---

## 4. Compliance Calendar

| Month | Activity | Owner |
|-------|----------|-------|
| January | Annual compliance plan approval | Compliance + Board |
| February | PCI DSS SAQ renewal | Security |
| March | SOC 2 evidence review (Q1) | Compliance |
| April | Vendor risk assessments | Compliance |
| May | Penetration test | Security |
| June | SOC 2 evidence review (Q2), DR test | Compliance, Engineering |
| July | Privacy impact assessment review | Privacy/Legal |
| August | Security awareness training | Security |
| September | SOC 2 evidence review (Q3) | Compliance |
| October | BCP review and tabletop exercise | Operations |
| November | Penetration test, Access review | Security |
| December | SOC 2 evidence review (Q4), Annual audit prep | Compliance |

**Continuous:** Vulnerability scanning, transaction monitoring, incident response, policy updates.
