# Part LII: Executive Dashboards

## 1. CEO Dashboard

### 1.1 Purpose
Strategic overview of business health, growth trajectory, and market position. Updated daily with real-time capability.

### 1.2 Key Metrics

| Metric | Definition | Target | Refresh |
|--------|-----------|--------|---------|
| **Total Payment Volume (TPV)** | Sum of all captured payments in period | Growing 20%+ MoM | Real-time |
| **Monthly Recurring Revenue (MRR)** | Subscription + usage revenue (monthly) | Growing 15%+ MoM | Daily |
| **Annual Run Rate (ARR)** | MRR x 12 | Path to next milestone | Daily |
| **Active Merchant Count** | Merchants with >= 1 payment in last 30 days | Growing 10%+ MoM | Daily |
| **Net Revenue Retention (NRR)** | Revenue from existing merchants vs. 12 months ago | >120% | Monthly |
| **Pipeline Value** | Weighted pipeline of prospects | 3x quarterly target | Weekly |
| **Merchant Growth** | New merchants added this month | Per plan | Daily |
| **Churn** | Merchants lost / total merchants | <5% annual | Monthly |

### 1.3 Dashboard Layout

```
┌─────────────────────────────────────────────────────────┐
│ CEO DASHBOARD                      [Jan 2024] [MTD/QTD] │
├──────────┬──────────┬──────────┬────────────────────────┤
│ TPV      │ MRR      │ Merchants│ NRR                    │
│ ₹142 Cr  │ ₹8.2L    │ 47       │ 132%                  │
│ ▲ 24%    │ ▲ 18%    │ ▲ 8 new  │ ▲ expanding           │
├──────────┴──────────┴──────────┴────────────────────────┤
│                                                          │
│ TPV Growth (12 months)              MRR Growth          │
│ [Line chart showing monthly growth] [Line chart]        │
│                                                          │
├──────────────────────────────┬───────────────────────────┤
│ Pipeline                     │ Key Wins This Month       │
│ ₹45L weighted pipeline      │ • Enterprise X signed     │
│ 12 qualified opportunities   │ • Merchant Y expanded 3x  │
│ 3 in negotiation            │ • Recovery hit ₹2Cr/month │
│ [Funnel visualization]      │                           │
├──────────────────────────────┴───────────────────────────┤
│ Platform Health                                          │
│ Uptime: 99.99% ✅ | Success Rate: 96.8% ✅ | 0 P1 inc. │
└─────────────────────────────────────────────────────────┘
```

---

## 2. CTO Dashboard

### 2.1 Purpose
System health, engineering velocity, and technical risk. Real-time with historical context.

### 2.2 Key Metrics

| Metric | Definition | Target | Alert Threshold |
|--------|-----------|--------|----------------|
| **System Uptime** | % of time API returns non-5xx responses | 99.99% | <99.95% |
| **API Latency (P50)** | Median response time | <200ms | >500ms |
| **API Latency (P99)** | 99th percentile response time | <2s | >5s |
| **Provider Failure Rate** | % of provider calls that fail | <3% per provider | >5% |
| **Incident Count (P1/P2)** | Critical/High severity incidents this month | 0 P1, <2 P2 | Any P1 |
| **Error Rate (5xx)** | Server errors / total requests | <0.1% | >0.5% |
| **Deployment Frequency** | Deploys to production per week | 5-10 | <2 (stalled) |
| **Change Failure Rate** | Deploys causing incident / total deploys | <5% | >15% |
| **Lead Time** | Commit to production time | <1 day | >3 days |
| **MTTR** | Mean time to recover from incidents | <30 min | >1 hour |

### 2.3 Dashboard Layout

```
┌─────────────────────────────────────────────────────────┐
│ CTO DASHBOARD                              [Real-time]  │
├──────────┬──────────┬──────────┬────────────────────────┤
│ Uptime   │ P99 Lat. │ Error %  │ Incidents (Month)     │
│ 99.993%  │ 1.2s     │ 0.03%   │ P1: 0 | P2: 1        │
│ ✅ SLO met│ ✅ <2s   │ ✅ <0.1% │ ✅ Within budget      │
├──────────┴──────────┴──────────┴────────────────────────┤
│                                                          │
│ Service Health Matrix                                    │
│ ┌──────────────┬────────┬─────────┬──────────┐         │
│ │ Service      │ Status │ Latency │ Error %  │         │
│ │ API Gateway  │ ✅     │ 12ms    │ 0.01%   │         │
│ │ Payment Svc  │ ✅     │ 45ms    │ 0.02%   │         │
│ │ Routing Svc  │ ✅     │ 8ms     │ 0.00%   │         │
│ │ Provider Adp │ ⚠️     │ 1.8s    │ 2.1%    │         │
│ │ Webhook Svc  │ ✅     │ 22ms    │ 0.01%   │         │
│ │ Ledger Svc   │ ✅     │ 35ms    │ 0.00%   │         │
│ └──────────────┴────────┴─────────┴──────────┘         │
│                                                          │
├──────────────────────────────┬───────────────────────────┤
│ Provider Status              │ Deployment Activity       │
│ Razorpay: 97.2% ✅          │ Last deploy: 2h ago ✅    │
│ Cashfree: 95.8% ⚠️         │ This week: 7 deploys      │
│ PayU: 94.1% ⚠️             │ Rollbacks: 0              │
│ [Health timeline chart]      │ [Deploy frequency chart]  │
├──────────────────────────────┴───────────────────────────┤
│ Infrastructure                                           │
│ CPU: 34% avg | Memory: 62% | DB Connections: 45/200     │
│ Kafka Lag: 0 | Redis Memory: 28% | Disk: 41%           │
└─────────────────────────────────────────────────────────┘
```

---

## 3. CFO Dashboard

### 3.1 Purpose
Financial health, unit economics, cash management, and cost control. Updated daily.

### 3.2 Key Metrics

| Metric | Definition | Target | Refresh |
|--------|-----------|--------|---------|
| **Gross Revenue** | Total platform fees collected | Per plan | Daily |
| **Gross Margin** | (Revenue - variable costs) / Revenue | >80% | Daily |
| **Provider Fees Paid** | Total fees to payment providers (pass-through) | Tracking | Daily |
| **Infrastructure Cost** | AWS + tools monthly cost | <15% of revenue | Monthly |
| **Operating Expenses** | Team + office + marketing | Per budget | Monthly |
| **Cash Runway** | Current cash / monthly burn | >12 months | Monthly |
| **Revenue per Transaction** | Total revenue / transaction count | Growing | Daily |
| **Cost per Transaction** | Total cost / transaction count | Declining | Monthly |
| **Accounts Receivable** | Outstanding invoices from merchants | <30 days | Weekly |
| **Settlement Accuracy** | Provider settlements matching records | 100% | Daily |

### 3.3 Dashboard Layout

```
┌─────────────────────────────────────────────────────────┐
│ CFO DASHBOARD                         [January 2024]    │
├──────────┬──────────┬──────────┬────────────────────────┤
│ Revenue  │ Margin   │ Runway   │ OpEx vs Budget        │
│ ₹8.2L    │ 82%      │ 14 mos  │ 92% (on track)       │
│ ▲ 18%    │ ▲ 3pp    │ ✅      │ ✅                    │
├──────────┴──────────┴──────────┴────────────────────────┤
│                                                          │
│ Revenue Breakdown                Cost Breakdown          │
│ ┌─────────────────────┐         ┌─────────────────────┐ │
│ │ Subscriptions: ₹3L  │         │ Team: ₹5.5L        │ │
│ │ Transaction: ₹1.5L  │         │ Infrastructure: ₹80K│ │
│ │ TPV Fees: ₹2.5L     │         │ Tools: ₹30K        │ │
│ │ Recovery: ₹1.2L     │         │ Sales/Mktg: ₹40K   │ │
│ └─────────────────────┘         │ Legal: ₹20K        │ │
│                                  └─────────────────────┘ │
├──────────────────────────────┬───────────────────────────┤
│ Cash Flow                    │ Settlement Status         │
│ Opening: ₹42L               │ Pending from providers:   │
│ + Revenue: ₹8.2L            │ ₹12.3L (expected T+2)    │
│ - Expenses: ₹7.2L           │ Overdue: ₹0              │
│ Closing: ₹43L               │ Match rate: 99.8% ✅     │
│ [12-month cash chart]        │                           │
├──────────────────────────────┴───────────────────────────┤
│ Unit Economics Trend                                     │
│ Rev/Txn: ₹8.5 (▲) | Cost/Txn: ₹1.2 (▼) | LTV/CAC: 8x│
└─────────────────────────────────────────────────────────┘
```

---

## 4. Payments Head Dashboard

### 4.1 Purpose
Payment processing performance, provider management, and operational efficiency. Real-time with drill-down.

### 4.2 Key Metrics

| Metric | Definition | Target | Alert |
|--------|-----------|--------|-------|
| **Authorization Rate** | Authorized / total attempts | >96% | <94% |
| **Capture Rate** | Captured / authorized | >99% | <98% |
| **Provider Success Rate** | Per-provider authorization rate | >95% each | <92% |
| **Recovery Rate** | Payments recovered / eligible failures | >40% | <30% |
| **Routing Efficiency** | Optimal provider selected / total decisions | >85% | <75% |
| **Refund Rate** | Refunds / total payments | <3% | >5% |
| **Chargeback Rate** | Disputes / total payments | <0.5% | >1% |
| **Webhook Delivery Rate** | Webhooks delivered within SLA | >99.5% | <99% |
| **Reconciliation Match Rate** | Auto-matched / total settlement lines | >99% | <98% |

### 4.3 Dashboard Layout

```
┌─────────────────────────────────────────────────────────┐
│ PAYMENTS HEAD DASHBOARD                    [Real-time]   │
├──────────┬──────────┬──────────┬────────────────────────┤
│ Auth Rate│ Recovery │ Refund % │ Chargeback %           │
│ 96.8%    │ 43%      │ 2.1%    │ 0.3%                  │
│ ▲ 1.2pp  │ ▲ 5pp    │ ✅ <3%  │ ✅ <0.5%              │
├──────────┴──────────┴──────────┴────────────────────────┤
│                                                          │
│ Provider Performance (Last 24h)                          │
│ ┌──────────┬────────┬───────┬────────┬───────┬───────┐ │
│ │Provider  │Success │P50 ms │P99 ms  │Volume │Status │ │
│ │Razorpay  │97.2%   │ 420   │ 1,800  │ 55%   │ ✅   │ │
│ │Cashfree  │95.8%   │ 380   │ 1,500  │ 30%   │ ⚠️   │ │
│ │PayU      │94.1%   │ 510   │ 2,200  │ 15%   │ ⚠️   │ │
│ └──────────┴────────┴───────┴────────┴───────┴───────┘ │
│                                                          │
├──────────────────────────────┬───────────────────────────┤
│ Failure Analysis             │ Recovery Performance      │
│                              │                           │
│ Top failures today:          │ Recovered today: ₹4.2L   │
│ 1. insufficient_funds (42%) │ Recovery rate: 43%        │
│ 2. processing_error (18%)   │ Avg recovery time: 1.8s   │
│ 3. card_expired (12%)       │                           │
│ 4. timeout (8%)             │ By method:                │
│ 5. fraud_block (6%)         │ Card: 48% recovery       │
│                              │ UPI: 35% recovery        │
│ [Category breakdown chart]   │ NB: 28% recovery         │
├──────────────────────────────┴───────────────────────────┤
│ Operations                                               │
│ Webhooks pending: 23 | Reconciliation: 99.2% matched    │
│ Active routing rules: 12 | AI recommendations: 2 pending│
└─────────────────────────────────────────────────────────┘
```

---

## 5. Dashboard Access Control

| Role | CEO | CTO | CFO | Payments Head | Custom |
|------|-----|-----|-----|---------------|--------|
| CEO Dashboard | ✅ | View | View | No | No |
| CTO Dashboard | View | ✅ | No | View | No |
| CFO Dashboard | ✅ | No | ✅ | No | No |
| Payments Dashboard | View | View | View | ✅ | Configurable |
| All Dashboards | Board Members (read-only) | | | | |

---

## 6. Alert Escalation from Dashboards

| Metric | Warning | Critical | Escalation |
|--------|---------|----------|------------|
| Uptime < 99.95% | CTO Slack | CTO + CEO PagerDuty | War room if < 99.9% |
| Success rate < 95% | Payments Head | CTO + Payments Head | Immediate investigation |
| Revenue decline > 10% MoM | CFO alert | CEO + CFO | Board notification |
| Cash runway < 6 months | CFO | CEO + CFO + Board | Fundraise initiation |
| P1 incident | CTO | CEO + CTO + Payments | Customer communication |
| Chargeback > 1% | Payments Head | CEO + Risk | Merchant suspension |

---

## 7. Dashboard Technical Implementation

| Aspect | Choice |
|--------|--------|
| Framework | Next.js 14 (App Router) |
| Charts | Recharts + Tremor |
| Real-time | WebSocket + React Query |
| Data sources | PostgreSQL (read replica), Redis (metrics cache), ClickHouse (analytics) |
| Caching | 10-second cache for real-time panels, 5-minute for aggregates |
| Export | PDF (via Puppeteer), CSV (server-generated) |
| Mobile | Responsive design + PWA for mobile alerts |
| Authentication | OAuth 2.0 + RBAC |
