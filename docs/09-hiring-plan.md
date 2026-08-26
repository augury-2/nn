# PAYOS - Hiring Plan

## Parts XXXIV-XXXVI: Organization Plan, Hiring Scorecards & Consulting/Advisory Matrix

---

## 1. Organization Plan by Phase

### 0-3 Months (Phase 0-1: Discovery + Technical Prototype)

**Team Size**: 3-5 people

| Role | Person | Status | Focus |
|------|--------|--------|-------|
| CEO/Co-founder | Founder 1 | Existing | Customer discovery, partnerships, fundraising, product vision |
| CTO/Co-founder | Founder 2 | Existing | Architecture, core engineering, technical decisions |
| Senior Backend Engineer | Hire 1 | **Must Hire** | Payment state machine, provider adapters, core infrastructure |
| Backend Engineer (Integrations) | Hire 2 | **Must Hire** | Provider integrations (Razorpay, Cashfree, PayU) |
| Payment Industry Advisor | Advisor 1 | **Advisory** | Introductions to providers, industry guidance |
| Regulatory Consultant | Advisor 2 | **Advisory** | PA/PG licensing guidance, regulatory strategy |

**Key Activities**:
- Complete customer discovery (30+ interviews)
- Build technical prototype with 2 providers
- Establish provider relationships
- Define regulatory positioning
- Raise pre-seed/seed funding (if needed)

**Burn Rate**: INR 8-12 lakhs/month
**Hiring Budget**: INR 60-90 lakhs/year (for 2 engineers)

---

### 3-6 Months (Phase 2: MVP)

**Team Size**: 6-8 people (add 3-4)

| Role | Person | Status | Focus |
|------|--------|--------|-------|
| CEO/Co-founder | Founder 1 | Existing | Sales, partnerships, fundraising |
| CTO/Co-founder | Founder 2 | Existing | Architecture, tech leadership |
| Senior Backend Engineer | Hire 1 | Existing | Payment core development |
| Backend Engineer (Integrations) | Hire 2 | Existing | Provider adapters, 4th provider |
| Frontend Engineer | Hire 3 | **Must Hire** | Merchant dashboard, checkout widget |
| DevOps/Platform Engineer | Hire 4 | **Must Hire** | Production infrastructure, CI/CD, monitoring |
| Payments Operations | Hire 5 | **Hire or Outsource** | Settlement operations, merchant support |
| Accountant | Hire 6 | **Fractional** | Books, GST, basic compliance |

**Key Activities**:
- Launch production platform with first 3-5 merchants
- Achieve PCI-adjacent security posture
- Build merchant dashboard
- Deploy production infrastructure
- Begin settlement operations

**Burn Rate**: INR 15-22 lakhs/month
**Hiring Budget**: INR 25-35 lakhs/year per new hire (engineers), INR 12-18 lakhs/year (ops/accountant)

---

### 6-12 Months (Phase 3: Pilot)

**Team Size**: 10-14 people (add 4-6)

| Role | Person | Status | Focus |
|------|--------|--------|-------|
| All previous | - | Existing | Continuing |
| Security Engineer | Hire 7 | **Must Hire** | PCI compliance, security architecture |
| Data Engineer | Hire 8 | **Must Hire** | Data pipelines, feature store, analytics |
| Payments Partnerships Lead | Hire 9 | **Must Hire** | Provider relationships, contracts |
| Backend Engineer (Core) | Hire 10 | **Must Hire** | Reconciliation product, scaling |
| Customer Success / Growth | Hire 11 | **Hire** | Merchant onboarding, retention |
| HR Lead | Hire 12 | **Hire** | Recruiting pipeline, people ops |
| Fintech Regulatory Counsel | Advisor -> Hire | **Advisory -> Full-time** | PA licensing, compliance framework |
| Fractional CFO | Advisor 3 | **Fractional** | Financial planning, fundraising support |

**Key Activities**:
- Scale to 20-50 merchants
- Launch reconciliation product
- Initiate PCI DSS certification
- Build data infrastructure for ML
- Begin fundraising (Seed/Series A)
- Establish compliance framework

**Burn Rate**: INR 30-45 lakhs/month
**Hiring Budget**: INR 30-50 lakhs/year per engineer, INR 25-40 lakhs/year for business roles

---

### 12-24 Months (Phase 4-5: Intelligence + Enterprise)

**Team Size**: 18-30+ people (add 8-16)

| Role | Person | Status | Focus |
|------|--------|--------|-------|
| All previous | - | Existing | Continuing in expanded roles |
| ML/AI Engineer | Hire 13 | **Must Hire** | Routing models, fraud models |
| ML/AI Engineer (2nd) | Hire 14 | **Must Hire** | Recovery models, feature engineering |
| Head of Risk | Hire 15 | **Must Hire** | Risk function, fraud prevention |
| Fraud/Risk Data Scientist | Hire 16 | **Hire** | Risk models, fraud analysis |
| Enterprise Sales Lead | Hire 17 | **Must Hire** | Enterprise revenue, large deals |
| Solutions Architect | Hire 18 | **Must Hire** | Technical sales, customer architecture |
| Customer Success (2nd) | Hire 19 | **Hire** | Portfolio management, expansion |
| Backend Engineers (2-3) | Hire 20-22 | **Must Hire** | Risk product, Payouts, scaling |
| Frontend Engineer (2nd) | Hire 23 | **Hire** | Additional UI (risk, reconcile, analytics) |
| Platform Engineer (2nd) | Hire 24 | **Hire** | Multi-region, auto-scaling |
| Compliance Officer | Hire 25 | **Must Hire** | SOC 2, PCI maintenance, compliance program |
| CFO (Full-time) | Hire 26 | **Hire** | Full financial leadership |
| Data Protection Counsel | Advisor 4 | **Advisory** | DPDP compliance, data governance |
| Strategy Consultant | Advisor 5 | **Fractional** | Growth strategy, fundraising |

**Key Activities**:
- Deploy ML routing in production
- Launch Risk product
- Expand to marketplace segment
- Enterprise sales motion
- Series A/B fundraising
- Achieve INR 50-500 crore monthly TPV

**Burn Rate**: INR 60-120 lakhs/month
**Hiring Budget**: INR 40-80 lakhs/year for senior hires, INR 25-50 lakhs/year for mid-level

---

## 2. Hiring Scorecards

### Scorecard: Senior Backend Engineer - Payment Core

**Role**: Senior Backend Engineer - Payment Core
**Phase**: 1 (First engineering hire)
**Compensation Range**: INR 35-55 LPA + ESOPs (0.5-1.5%)

#### Mission
Build the foundational payment processing engine that every other PAYOS product depends on. Own the core state machine, transaction lifecycle, provider abstraction layer, and reliability guarantees.

#### Responsibilities (First 6 Months)
1. Design and implement payment state machine (all states, transitions, error handling)
2. Build provider adapter framework (standardized interface definition)
3. Implement 2-3 provider adapters (Razorpay, Cashfree)
4. Build webhook engine (reliable delivery with retry)
5. Design PostgreSQL schema for transactions and payments
6. Implement idempotency and duplicate prevention
7. Build basic monitoring and alerting for payment flows
8. Establish code review standards and testing practices
9. Participate in on-call rotation for payment system
10. Mentor incoming backend engineers

#### Must-Have Skills
- Go programming (3+ years production experience)
- PostgreSQL (advanced: transactions, locking, performance tuning)
- Distributed systems design (consistency, availability, partition tolerance)
- REST API design and implementation
- Payment system knowledge (authorization, capture, settlement lifecycle)
- Testing discipline (unit, integration, end-to-end)
- Production debugging (logs, traces, metrics)
- Event-driven architecture (Kafka, NATS, or similar)

#### Nice-to-Have Skills
- Redis (advanced patterns: distributed locks, streams, pub/sub)
- Docker/Kubernetes deployment experience
- gRPC for internal communication
- PCI DSS compliant system design
- Experience with multiple payment provider APIs
- Open-source contributions
- Experience at payments company (Stripe, Razorpay, Adyen, etc.)

#### Years of Experience
- Total: 7-12 years
- In Go or similar systems language: 3+ years
- In payment/fintech domain: 2+ years (strongly preferred)
- In distributed systems: 3+ years

#### Preferred Previous Companies
- Payment companies: Stripe, Razorpay, Cashfree, PayU, Juspay, Adyen
- Fintech: PhonePe, CRED, Groww, Zerodha (tech teams)
- Infrastructure: Google, Amazon (payments), Flipkart (payments), Swiggy/Zomato (payments)
- Any company with high-throughput transaction processing

#### Interview Process

**Stage 1: Technical Screen (45 min)**
- Resume deep-dive on payment/fintech experience
- System design question: "Design a payment retry system that handles multiple providers"
- Coding: Simple state machine implementation in Go

**Stage 2: System Design (60 min)**
- "Design a payment orchestration system that routes to multiple providers"
- Probe on: consistency guarantees, failure handling, idempotency, scalability
- Expected: Clear thinking about trade-offs, practical not theoretical

**Stage 3: Coding (90 min)**
- Implement a provider adapter with proper error handling
- Handle edge cases: timeout, partial response, retry logic
- Focus on production-quality code (error handling, logging, testing)

**Stage 4: Domain Knowledge (45 min)**
- Discussion on payment flows (authorization, capture, refund, chargeback)
- Discussion on failure modes and how to handle them
- Experience with specific payment providers

**Stage 5: Culture Fit + Founder Chat (45 min)**
- Motivation and alignment with PAYOS mission
- Working style in early-stage startup
- Ownership mentality assessment
- Communication skills

#### Take-Home Assignment (Alternative to Stage 3)
**Duration**: 4-6 hours over a weekend

**Brief**: Build a mock payment service in Go that:
1. Accepts payment requests via REST API
2. Routes to one of two mock providers (configurable)
3. Handles provider failures with fallback
4. Implements idempotency (duplicate requests return same result)
5. Tracks payment state transitions
6. Includes tests

**Evaluation Criteria**:
- Code quality (readability, structure, naming)
- Error handling (graceful degradation, meaningful errors)
- Testing approach (coverage, edge cases)
- State management (correct transitions, no invalid states)
- API design (RESTful, consistent, documented)
- Production readiness indicators (logging, monitoring hooks)

#### Evaluation Rubric

| Dimension | Weight | 1 (Reject) | 3 (Adequate) | 5 (Exceptional) |
|-----------|--------|-------------|---------------|------------------|
| Technical Depth | 25% | Surface-level knowledge | Solid understanding | Deep expertise with edge cases |
| System Design | 25% | Cannot design at scale | Standard patterns, some gaps | Novel solutions, anticipates problems |
| Code Quality | 20% | Buggy, hard to read | Functional, readable | Production-ready, elegant |
| Domain Knowledge | 15% | No payment experience | Basic understanding | Deep payment system expertise |
| Communication | 10% | Unclear explanations | Clear communication | Excellent at explaining complex systems |
| Culture Fit | 5% | Misaligned with startup pace | Comfortable with ambiguity | Thrives in early-stage, high ownership |

**Hire if**: Average score >= 3.5 AND no dimension below 2
**Strong Hire if**: Average score >= 4.0 AND domain knowledge >= 4

#### Red Flags
- Cannot explain payment state machine transitions
- No experience with distributed transactions
- Does not think about failure modes proactively
- Code does not include error handling or tests
- Cannot explain trade-offs (just states opinions)
- Needs detailed specifications to build (low ambiguity tolerance)
- No ownership of past production issues ("that was another team")
- Wants to use microservices for everything from Day 1

---

### Scorecard: ML/AI Engineer - Routing Optimization

**Role**: ML/AI Engineer - Routing Optimization
**Phase**: 3-4
**Compensation Range**: INR 40-70 LPA + ESOPs (0.3-0.8%)

#### Mission
Build the ML models that power intelligent payment routing, transforming PAYOS from a routing platform into a self-optimizing payment intelligence engine.

#### Responsibilities (First 6 Months)
1. Analyze existing routing data (500K+ transactions) and identify patterns
2. Build feature engineering pipeline for routing model
3. Train and evaluate first GBM routing model (offline)
4. Deploy model in shadow mode (compare to production decisions)
5. Design A/B testing framework for routing model evaluation
6. Build model monitoring (drift, degradation, performance)
7. Implement Thompson Sampling exploration overlay
8. Graduate model to production with canary deployment

#### Must-Have Skills
- Python (production ML code, not just notebooks)
- Gradient Boosted Trees (XGBoost or LightGBM) in production
- Feature engineering for tabular data
- A/B testing and statistical hypothesis testing
- Model serving (low-latency inference, <50ms)
- Experiment design (statistical power, sample size, MDE)
- Data analysis (Pandas, SQL, visualization)
- Production ML systems (model registry, retraining, monitoring)

#### Nice-to-Have Skills
- Contextual bandit algorithms (LinUCB, Thompson Sampling)
- Reinforcement learning fundamentals
- Real-time feature stores (Redis, Feast)
- Go (for inference service integration)
- Payment domain knowledge
- Causal inference methods
- Online learning algorithms

#### Years of Experience
- Total: 5-10 years
- In ML engineering (production): 3+ years
- In recommendation/ranking/routing problems: 2+ years
- In tabular data ML (not just NLP/CV): 2+ years

#### Preferred Previous Companies
- ML-heavy companies: Google, Meta, Netflix, Uber (ML Eng teams)
- Fintech ML: CRED, Razorpay, PhonePe (data science/ML teams)
- Ad tech: InMobi, Criteo, RTB systems (real-time bidding is similar)
- Recommendation systems: Flipkart, Amazon, Swiggy recommendations
- Any company doing real-time ML at scale

#### Interview Process

**Stage 1: ML Fundamentals (60 min)**
- Discussion of past ML projects (what worked, what did not, how measured)
- ML system design: "Design an ML system for real-time payment routing"
- Statistics: Sample size calculation, A/B test evaluation

**Stage 2: Coding + ML (90 min)**
- Given a dataset of payment transactions with outcomes, build a routing model
- Feature engineering, model training, evaluation
- Focus on methodology, not just code

**Stage 3: System Design (60 min)**
- "Design the end-to-end ML system for routing optimization"
- Training pipeline, feature store, serving, monitoring, fallback
- Probe on: latency requirements, exploration, model updates

**Stage 4: Domain Deep-Dive (45 min)**
- Exploration vs. exploitation tradeoffs
- How to handle delayed feedback (settlement confirmation)
- Feature engineering for payment data
- How to measure model improvement rigorously

**Stage 5: Culture Fit + Team Discussion (45 min)**
- Collaboration with engineering teams
- Communication of model behavior to non-ML stakeholders
- Ownership mentality for production systems

#### Take-Home Assignment
**Duration**: 6-8 hours over a weekend

**Brief**: Given a CSV of 100,000 payment transactions with attributes (provider, amount, card_type, time, outcome), build a routing model that:
1. Predicts probability of success for each provider
2. Selects optimal provider for each transaction
3. Evaluates improvement vs. random/majority routing
4. Handles the exploration-exploitation tradeoff
5. Discusses what features would improve the model

**Evaluation Criteria**:
- Feature engineering quality and creativity
- Model selection and justification
- Evaluation methodology (proper train/test split, appropriate metrics)
- Understanding of business metric (success rate improvement, not just AUC)
- Code quality and reproducibility
- Discussion of limitations and improvements

#### Red Flags
- Only works in notebooks, cannot write production code
- Cannot explain model behavior (just "it works")
- Does not think about exploration (pure exploitation)
- Ignores latency/serving requirements
- Cannot design A/B tests (just trains models)
- No experience with tabular data (only NLP/CV)
- Cannot communicate findings to non-technical audience

---

### Scorecard: DevOps/Platform Engineer

**Role**: DevOps/Platform Engineer
**Phase**: 2
**Compensation Range**: INR 30-50 LPA + ESOPs (0.3-0.8%)

#### Mission
Build production infrastructure that enables 99.99% uptime for payment processing, with secure, scalable, and cost-efficient deployment.

#### Responsibilities (First 6 Months)
1. Set up production AWS infrastructure (Terraform: VPC, EKS/ECS, RDS, ElastiCache)
2. Build CI/CD pipeline (GitHub Actions: lint, test, build, scan, deploy)
3. Implement monitoring and alerting (Prometheus, Grafana, PagerDuty)
4. Set up logging pipeline (structured logs, centralized, searchable)
5. Implement secrets management (Vault or AWS Secrets Manager)
6. Configure auto-scaling and load balancing
7. Build disaster recovery (automated backups, multi-AZ, tested failover)
8. Support PCI DSS infrastructure requirements (network segmentation, encryption)

#### Must-Have Skills
- AWS (deep experience: EKS/ECS, RDS, ElastiCache, VPC, IAM, S3, CloudWatch)
- Terraform (production IaC, modules, state management)
- Docker + Kubernetes (or ECS with thorough understanding)
- CI/CD design (GitHub Actions or similar)
- Linux systems administration
- Monitoring (Prometheus, Grafana, or Datadog)
- Networking (VPC, subnets, security groups, load balancers)

#### Nice-to-Have Skills
- PCI DSS infrastructure experience
- Go (for tooling and automation)
- Service mesh (Istio or Linkerd)
- Cost optimization (AWS pricing, reserved instances, spot)
- Chaos engineering (Gremlin, LitmusChaos)
- Multi-region deployment patterns

#### Years of Experience
- Total: 5-8 years
- In AWS: 3+ years
- In production systems (99.9%+ SLA): 2+ years
- With Terraform: 2+ years

#### Preferred Previous Companies
- Fintech: Any payment company or high-compliance environment
- Scale: Companies handling >1000 RPS (Flipkart, Swiggy, Razorpay, PhonePe)
- Cloud-native: Startups with production Kubernetes
- Banks: Technology teams at modern banks

#### Interview Process

**Stage 1: Infrastructure Design (60 min)**
- "Design production infrastructure for a payment platform on AWS"
- Expected: VPC design, compute, database, caching, monitoring, security
- Probe: Cost optimization, scaling, disaster recovery

**Stage 2: Hands-On (60 min)**
- Write Terraform for a specific component (e.g., RDS with read replica + security)
- Debug a simulated production issue (given logs and metrics)
- CI/CD pipeline design for a Go service

**Stage 3: Security and Compliance (45 min)**
- Network segmentation for PCI compliance
- Secrets management approach
- Encryption (at rest, in transit)
- Access control design

**Stage 4: Culture Fit (30 min)**
- On-call philosophy
- Incident response experience
- Documentation habits
- Working with development teams

#### Red Flags
- Only knows one cloud provider superficially
- Cannot explain why choices are made (cargo culting)
- No experience with production incidents
- Does not think about cost
- Security as afterthought
- Cannot write IaC (only clicks in console)

---

### Scorecard: Frontend Engineer

**Role**: Frontend Engineer
**Phase**: 1-2
**Compensation Range**: INR 25-45 LPA + ESOPs (0.3-1.0%)

#### Mission
Build the merchant-facing experiences (dashboard, checkout, docs) that make PAYOS accessible and delightful to use.

#### Responsibilities (First 6 Months)
1. Build merchant authentication and onboarding flow
2. Build transaction dashboard (list, search, filter, detail view)
3. Build analytics page (charts, metrics, time series)
4. Create routing configuration interface
5. Build interactive API documentation
6. Create embeddable checkout widget
7. Implement WebSocket for real-time updates
8. Ensure responsive design and accessibility

#### Must-Have Skills
- React + TypeScript (3+ years production)
- Next.js or similar SSR framework
- State management (Redux, Zustand, or React Query)
- Data visualization (Chart.js, D3, Recharts, or similar)
- CSS/Tailwind (responsive, accessible design)
- Testing (Jest, React Testing Library, Cypress/Playwright)
- REST API integration

#### Nice-to-Have Skills
- WebSocket/real-time data
- Embeddable widget development (iframes, web components)
- Design systems (building component libraries)
- Accessibility (WCAG 2.1)
- Performance optimization (bundle splitting, lazy loading)
- Payment checkout flow experience

#### Years of Experience
- Total: 4-8 years
- In React/TypeScript: 3+ years
- In B2B SaaS dashboard: 2+ years (preferred)

#### Interview Process

**Stage 1: Technical Screen (45 min)**
- React fundamentals and TypeScript
- Architecture discussion: "How would you build a real-time transaction dashboard?"
- Component design discussion

**Stage 2: Coding (90 min)**
- Build a small feature (e.g., transaction table with filtering and real-time updates)
- Focus on code quality, component design, TypeScript usage

**Stage 3: System Design (45 min)**
- "Design the frontend architecture for a multi-product payment platform"
- Routing, state management, API layer, component library

**Stage 4: Portfolio Review + Culture (45 min)**
- Review past work (live demos, code samples, design decisions)
- Design sensibility (can they make good UI decisions?)
- Culture fit and ownership

#### Red Flags
- Cannot work without detailed mockups/designs
- No TypeScript experience (only JavaScript)
- No testing habit
- Cannot build responsive layouts
- Only experience with simple landing pages (no complex data UIs)

---

## 3. Role Classification Matrix

### Must Hire vs. Outsource vs. Advisory vs. Fractional vs. Hire Later

| Role | Classification | Phase | Rationale |
|------|---------------|-------|-----------|
| Senior Backend (Payment Core) | **Must Hire** | 1 | Core competency, cannot outsource |
| Backend (Integrations) | **Must Hire** | 1-2 | Core competency, provider knowledge critical |
| Frontend Engineer | **Must Hire** | 1-2 | Continuous iteration needed, full-time presence |
| DevOps/Platform Engineer | **Must Hire** | 2 | Production reliability, ongoing ownership needed |
| Security Engineer | **Must Hire** | 2-3 | PCI compliance requires dedicated ownership |
| Data Engineer | **Must Hire** | 3 | Data infrastructure is core to ML strategy |
| ML/AI Engineer | **Must Hire** | 3-4 | Core differentiator, cannot outsource |
| Payment Industry Advisor | **Advisory** | 1 | 4-8 hrs/month sufficient, need connections not execution |
| Regulatory Consultant | **Advisory -> Hire** | 1-3 | Advisory initially, full-time once licensing needed |
| Strategy Consultant | **Fractional** | 3 | Periodic input, not daily execution |
| CFO | **Fractional -> Hire** | 2-4 | Part-time until financial complexity warrants full-time |
| Accountant | **Outsource -> Hire** | 2-3 | Can use CA firm initially, hire when volume demands |
| Legal Counsel | **Outsource** | 1-3 | Use law firm for contracts, hire for compliance later |
| Logo/Brand Design | **Outsource** | 1-2 | One-time project, not ongoing need |
| Penetration Testing | **Outsource** | 2+ | Annual engagement, not full-time need |
| SOC 2 Auditor | **Outsource** | 3+ | Annual audit, specialized firm |
| PR/Communications | **Outsource** | 3+ | Periodic campaigns, not daily need |
| Payroll Management | **Outsource** | 1+ | Use payroll provider (Razorpay Payroll, etc.) |
| Office Management | **Hire Later** | 4+ | Remote-first until office needed |
| Head of Risk | **Hire** | 3-4 | Full-time once risk product is being built |
| Enterprise Sales | **Hire Later** | 4-5 | Not needed until enterprise product ready |
| Customer Success | **Hire** | 3-4 | Needed once 10+ merchants active |
| HR Lead | **Hire** | 3 | Needed once team hits 10+ people |

---

## 4. Consulting/Advisory Matrix

| Advisor Role | Engagement | Hours/Month | Monthly Retainer (INR) | ESOP Grant | Key Deliverables |
|-------------|-----------|-------------|----------------------|------------|------------------|
| Payment Industry Advisor | Advisory Board | 4-8 | 50,000-1,00,000 | 0.1-0.3% (4-year vest) | Provider intros, industry guidance, sales support |
| Regulatory Consultant | Retainer | 8-12 | 75,000-1,50,000 | 0.05-0.15% | PA licensing strategy, regulatory filings, compliance advice |
| Strategy Consultant | Project-based | 10-20 | 1,00,000-2,00,000 | 0.05-0.1% | Market analysis, financial models, fundraising support |
| Fractional CFO | Part-time | 15-25 | 1,50,000-3,00,000 | 0.1-0.3% | Financial planning, fundraising, board reporting |
| Security Advisor | Quarterly review | 4-6 | 30,000-60,000 | 0.02-0.05% | Security architecture review, PCI guidance |
| Data Protection Advisor | As-needed | 4-8 | 40,000-80,000 | 0.02-0.05% | DPDP compliance, data governance framework |
| UI/UX Design Advisor | Project-based | 8-12 | 60,000-1,20,000 | None (paid) | Design system, UX reviews, checkout optimization |
| Investor/Board Advisor | Board meetings | 2-4 | 0 (equity only) | 0.25-1.0% | Strategic advice, intros, fundraising support |

### Advisory Engagement Structure

**Tier 1: Strategic Advisors (0.2-1.0% equity, 4-year vest)**
- Payment Industry Advisor
- Key investor or serial founder advisor
- Engagement: Monthly 1:1, quarterly deeper sessions, available for ad-hoc calls
- Expected: Intros, strategic input, deal support

**Tier 2: Domain Advisors (0.05-0.15% equity + retainer)**
- Regulatory Consultant
- Fractional CFO
- Strategy Consultant
- Engagement: Specific deliverables, project-based work, regular check-ins
- Expected: Tangible outputs (filings, models, strategies)

**Tier 3: Technical Advisors (paid retainer, small equity optional)**
- Security Advisor
- Data Protection Advisor
- Design Advisor
- Engagement: Periodic reviews, on-call for questions
- Expected: Reviews, recommendations, quality assurance

### When to Convert Advisor to Full-Time

| Signal | Action |
|--------|--------|
| Spending >20 hrs/month on advisory | Evaluate full-time conversion |
| Critical function with no owner | Must hire (advisor fills gap but not sustainable) |
| Regulatory requirement for full-time officer | Convert or hire new person |
| Advisor wants deeper involvement | Offer full-time role |
| Advisory insufficient for execution speed | Hire full-time executor |

---

## 5. Compensation Benchmarks (India, 2024)

### Engineering Roles

| Role | Experience | Base Salary Range (LPA) | ESOP (4-year vest) | Total Comp (Year 1) |
|------|-----------|------------------------|--------------------|--------------------|
| Senior Backend (Payment Core) | 7-12 yrs | 35-55 | 0.5-1.5% | 40-65 |
| Backend (Integrations) | 4-7 yrs | 25-40 | 0.3-0.8% | 28-45 |
| Frontend | 4-8 yrs | 25-45 | 0.3-1.0% | 28-50 |
| DevOps/Platform | 5-8 yrs | 30-50 | 0.3-0.8% | 33-55 |
| Security Engineer | 6-10 yrs | 35-55 | 0.2-0.5% | 38-58 |
| Data Engineer | 5-8 yrs | 30-50 | 0.2-0.5% | 33-53 |
| ML/AI Engineer | 5-10 yrs | 40-70 | 0.3-0.8% | 45-78 |

### Business Roles

| Role | Experience | Base Salary Range (LPA) | ESOP (4-year vest) | Total Comp (Year 1) |
|------|-----------|------------------------|--------------------|--------------------|
| CPO | 10+ yrs | 50-80 | 1.0-2.5% | 55-90 |
| Enterprise Sales Lead | 8+ yrs | 35-55 + variable | 0.3-0.8% | 50-80 (OTE) |
| Solutions Architect | 6+ yrs | 30-50 | 0.2-0.5% | 33-53 |
| Customer Success | 5+ yrs | 20-35 | 0.1-0.3% | 22-38 |
| Payments Partnerships | 8+ yrs | 30-50 | 0.3-0.8% | 33-55 |
| Head of Risk | 10+ yrs | 40-65 | 0.3-0.8% | 44-70 |
| CFO | 12+ yrs | 50-80 | 0.5-1.5% | 55-88 |
| HR Lead | 6+ yrs | 20-35 | 0.1-0.3% | 22-38 |

### Compensation Philosophy

1. **Base salary at 60-75th percentile** of market (competitive but not top-of-market)
2. **Generous ESOP** to compensate for below-top-market base (early-stage premium)
3. **ESOP vesting**: 4-year vest with 1-year cliff, monthly vesting after cliff
4. **Refresh grants** annually for high performers
5. **No variable/bonus** for engineering (salary + equity), variable for sales
6. **Benefits**: Health insurance (family), learning budget, remote work flexibility

---

## 6. Sourcing Strategy

### Where to Find Payment Engineers (India)

| Source | Quality | Volume | Cost |
|--------|---------|--------|------|
| Referrals from payment company employees | Very High | Low | INR 1-3 lakh referral bonus |
| LinkedIn outreach (payment company alumni) | High | Medium | Time + InMail credits |
| Fintech meetups/conferences (Payments Council, etc.) | Medium-High | Low | Event attendance |
| Targeted job boards (AngelList, Wellfound) | Medium | Medium | Free or low cost |
| Recruiting agency (fintech specialist) | High | Medium | 15-20% of CTC |
| Open-source community (Hyperswitch contributors) | High | Very Low | Time + relationship |
| Technical blog/content (attract inbound) | Medium | Low | Content creation time |
| Campus recruiting (IITs, IIITs for junior) | Medium | High | INR 1-2 lakh/campus |

### Interview Timeline (Target)

| Stage | Timeline | Responsible |
|-------|----------|-------------|
| Resume screen | 24 hours | Hiring manager |
| Phone screen | Within 3 days | Hiring manager or senior engineer |
| Technical rounds | Within 7 days of screen | Interview panel |
| Take-home (if applicable) | 5 days to complete | Candidate |
| Final round | Within 3 days of technical | Founders |
| Offer | Same day as final round decision | Founders + HR |
| **Total time: Sourced to offer** | **14-21 days** | - |

### Closing Strategy for Top Candidates

1. **Speed**: Decision within 24 hours of final round
2. **Mission**: Articulate the payment infrastructure opportunity (massive market, real problem)
3. **Equity**: Explain ESOP value with scenario modeling
4. **Autonomy**: First 5-10 hires have outsized ownership of domains
5. **Learning**: Payment domain expertise is valuable and transferable
6. **Founder access**: Direct collaboration with founders (not buried in hierarchy)
7. **Flexibility**: Remote-first, flexible hours, work-life balance respect
