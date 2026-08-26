# Part XXVII: Dashboard Design

## 1. Dashboard Architecture Overview

The PAYOS dashboard provides role-specific views of payment operations, financial health, and system performance. Each dashboard is designed for its primary user persona with appropriate data access controls.

---

## 2. Executive Dashboard

### 2.1 Target Users
CEO, CFO, VP of Payments, Board Members

### 2.2 Design Philosophy
High-level metrics with trend indicators. No operational detail. Focus on business health, growth, and financial performance.

### 2.3 Layout

```
┌─────────────────────────────────────────────────────────────────────┐
│ PAYOS Executive Dashboard                    Period: [Last 30 Days] │
├────────────────┬────────────────┬────────────────┬──────────────────┤
│ Total Volume   │ Revenue        │ Success Rate   │ Active Merchants │
│ INR 45.2 Cr   │ INR 12.4 L     │ 96.8%          │ 47               │
│ ▲ 23% MoM     │ ▲ 31% MoM     │ ▲ 1.2pp MoM   │ ▲ 8 new          │
├────────────────┴────────────────┴────────────────┴──────────────────┤
│                                                                      │
│ ┌──────────────────────────────┐ ┌───────────────────────────────┐  │
│ │ TPV Trend (12 months)        │ │ Revenue Trend (12 months)     │  │
│ │ [Line chart with growth]     │ │ [Stacked: txn fees, subs,     │  │
│ │                              │ │  recovery fees]               │  │
│ └──────────────────────────────┘ └───────────────────────────────┘  │
│                                                                      │
│ ┌──────────────────────────────┐ ┌───────────────────────────────┐  │
│ │ Failed Payment Recovery      │ │ Provider Performance          │  │
│ │ INR 2.1 Cr recovered        │ │ [Bar chart: success rate      │  │
│ │ 4.7% of total volume        │ │  per provider]                │  │
│ │ [Recovery rate trend]        │ │                               │  │
│ └──────────────────────────────┘ └───────────────────────────────┘  │
│                                                                      │
│ ┌──────────────────────────────┐ ┌───────────────────────────────┐  │
│ │ Cost Breakdown               │ │ Provider Distribution         │  │
│ │ Provider fees: INR 8.2L      │ │ Razorpay: 55% | Cashfree: 30%│  │
│ │ Infrastructure: INR 1.1L     │ │ PayU: 15%                     │  │
│ │ Gross Margin: 72%            │ │ [Pie chart]                   │  │
│ └──────────────────────────────┘ └───────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────┘
```

### 2.4 Metrics

| Metric | Calculation | Refresh |
|--------|-------------|---------|
| Total Payment Volume | Sum of captured payment amounts | Real-time |
| Platform Revenue | Sum of platform_fee across payments | Real-time |
| Success Rate | Successful payments / total attempts | 1-minute |
| Failed Payment Recovery | Volume recovered through retry routing | Real-time |
| Provider Performance | Success rate per provider | 5-minute |
| Cost Breakdown | Provider fees + infrastructure costs | Hourly |
| Active Merchants | Merchants with >= 1 payment in period | Daily |
| MoM Growth | Current month vs previous month | Daily |

---

## 3. Transaction Explorer

### 3.1 Target Users
Payment Operations, Merchant Support, Engineering

### 3.2 Design Philosophy
Deep drill-down capability. Every transaction tells a complete story: intent, attempts, routing decisions, provider responses, webhooks, refunds, disputes, and settlement.

### 3.3 Layout

```
┌─────────────────────────────────────────────────────────────────────┐
│ Transaction Explorer                                                 │
├─────────────────────────────────────────────────────────────────────┤
│ Filters: [Status ▼] [Provider ▼] [Method ▼] [Date Range] [Search] │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│ ┌─────────────────────────────────────────────────────────────────┐ │
│ │ Transaction List                                                 │ │
│ │ ┌───────┬────────┬─────────┬──────────┬────────┬────────────┐  │ │
│ │ │ ID    │ Amount │ Status  │ Provider │ Method │ Time       │  │ │
│ │ ├───────┼────────┼─────────┼──────────┼────────┼────────────┤  │ │
│ │ │pi_123 │ ₹1,000 │✅ Succ  │Razorpay  │ Card   │ 10:30:05  │  │ │
│ │ │pi_124 │ ₹5,000 │❌ Fail  │Cashfree  │ UPI    │ 10:30:12  │  │ │
│ │ │pi_125 │ ₹2,500 │🔄 Proc  │Razorpay  │ Card   │ 10:30:18  │  │ │
│ │ └───────┴────────┴─────────┴──────────┴────────┴────────────┘  │ │
│ └─────────────────────────────────────────────────────────────────┘ │
│                                                                      │
│ ═══════════════ TRANSACTION DETAIL (pi_123) ═══════════════════════  │
│                                                                      │
│ ┌─────────────────────────────────────────────────────────────────┐ │
│ │ Payment Intent: pi_01HQXYZ123456789                             │ │
│ │ Merchant: ACME Store | Customer: John Doe                       │ │
│ │ Amount: INR 1,000.00 | Currency: INR                            │ │
│ │ Status: SUCCEEDED | Created: 2024-01-15 10:30:00                │ │
│ └─────────────────────────────────────────────────────────────────┘ │
│                                                                      │
│ ┌─────────────────────────────────────────────────────────────────┐ │
│ │ ATTEMPT TIMELINE                                                 │ │
│ │                                                                   │ │
│ │ Attempt #1 (Razorpay)                                           │ │
│ │ ├─ 10:30:01 Routing Decision: Razorpay (score: 0.87)           │ │
│ │ ├─ 10:30:01 Risk Check: APPROVE (score: 0.12)                  │ │
│ │ ├─ 10:30:01 Sent to Provider                                    │ │
│ │ ├─ 10:30:02 Provider Response: DECLINED (insufficient_funds)    │ │
│ │ ├─ 10:30:02 Failure: SOFT_DECLINE, retryable=true              │ │
│ │ └─ Latency: 850ms                                               │ │
│ │                                                                   │ │
│ │ Attempt #2 (Cashfree)                                           │ │
│ │ ├─ 10:30:03 Routing Decision: Cashfree (fallback, score: 0.82) │ │
│ │ ├─ 10:30:03 Sent to Provider                                    │ │
│ │ ├─ 10:30:05 Provider Response: CAPTURED                        │ │
│ │ └─ Latency: 1,200ms                                             │ │
│ │                                                                   │ │
│ │ Total Latency: 4,500ms (including retry)                        │ │
│ └─────────────────────────────────────────────────────────────────┘ │
│                                                                      │
│ ┌──────────────────┐ ┌──────────────────┐ ┌──────────────────────┐ │
│ │ Webhooks         │ │ Refunds          │ │ Settlement           │ │
│ │ Delivered: 2     │ │ None             │ │ Pending (T+2)        │ │
│ │ ✅ intent.succ   │ │                  │ │ Expected: Jan 17     │ │
│ │ ✅ payment.cap   │ │                  │ │                      │ │
│ └──────────────────┘ └──────────────────┘ └──────────────────────┘ │
└─────────────────────────────────────────────────────────────────────┘
```

### 3.4 Detail Panels

| Panel | Content |
|-------|---------|
| Payment Overview | Intent ID, amount, currency, status, timestamps, merchant, customer |
| Attempts | All attempts with provider, status, latency, error details |
| Routing Decisions | Why each provider was selected, candidates considered, scores |
| Provider Responses | Raw (sanitized) provider responses for debugging |
| Webhooks | All webhook events sent to merchant for this payment |
| Refunds | Any refunds with status, amount, provider |
| Disputes | Any disputes with status, evidence deadline |
| Settlement | Settlement batch, reconciliation status |
| Audit Trail | All state changes with actor and timestamp |

---

## 4. Routing Dashboard

### 4.1 Target Users
Payments Operations, Engineering, Product

### 4.2 Layout

```
┌─────────────────────────────────────────────────────────────────────┐
│ Routing Dashboard                              Period: [Last 24h]    │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│ ┌─────────────────────────────────────────────────────────────────┐ │
│ │ Provider Performance Matrix                                      │ │
│ │ ┌──────────┬─────────┬──────┬─────────┬──────────┬───────────┐ │ │
│ │ │Provider  │Success% │Cost  │P50 (ms) │P99 (ms)  │Traffic %  │ │ │
│ │ ├──────────┼─────────┼──────┼─────────┼──────────┼───────────┤ │ │
│ │ │Razorpay  │ 97.2%   │1.8%  │  420    │  1,800   │   55%     │ │ │
│ │ │Cashfree  │ 95.8%   │1.6%  │  380    │  1,500   │   30%     │ │ │
│ │ │PayU      │ 94.1%   │2.0%  │  510    │  2,200   │   15%     │ │ │
│ │ └──────────┴─────────┴──────┴─────────┴──────────┴───────────┘ │ │
│ └─────────────────────────────────────────────────────────────────┘ │
│                                                                      │
│ ┌──────────────────────────────┐ ┌───────────────────────────────┐  │
│ │ Failure Categories           │ │ Traffic Distribution          │  │
│ │ by Provider                  │ │ (Sankey: method -> provider)  │  │
│ │                              │ │                               │  │
│ │ [Stacked bar chart]          │ │ Card ──────── Razorpay (70%) │  │
│ │ hard_decline | soft_decline  │ │       └───── Cashfree (30%)  │  │
│ │ timeout | error | fraud      │ │ UPI ─────── Cashfree (60%)   │  │
│ │                              │ │      └───── Razorpay (40%)   │  │
│ └──────────────────────────────┘ └───────────────────────────────┘  │
│                                                                      │
│ ┌──────────────────────────────┐ ┌───────────────────────────────┐  │
│ │ Routing Strategy Perf.       │ │ Retry Success Rate            │  │
│ │                              │ │                               │  │
│ │ success_optimized: 97.5%     │ │ Overall: 43%                  │  │
│ │ cost_optimized: 95.1%        │ │ After soft_decline: 62%       │  │
│ │ weighted: 96.2%              │ │ After timeout: 38%            │  │
│ │ priority: 94.8%              │ │ After error: 21%              │  │
│ └──────────────────────────────┘ └───────────────────────────────┘  │
│                                                                      │
│ ┌─────────────────────────────────────────────────────────────────┐ │
│ │ Active Routing Rules                                             │ │
│ │ ┌──────┬─────────────────────────┬──────────┬─────────┬──────┐ │ │
│ │ │ Prio │ Rule Name               │ Strategy │ Traffic │Status│ │ │
│ │ │  1   │ High-value Card Routing │ success  │  12%    │ ✅  │ │ │
│ │ │  2   │ UPI Default             │ weighted │  35%    │ ✅  │ │ │
│ │ │  3   │ Cost Optimization       │ cost     │  53%    │ ✅  │ │ │
│ │ └──────┴─────────────────────────┴──────────┴─────────┴──────┘ │ │
│ └─────────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 5. Reconciliation Dashboard

### 5.1 Target Users
Finance Team, Operations, Compliance

### 5.2 Layout

```
┌─────────────────────────────────────────────────────────────────────┐
│ Reconciliation Dashboard                     Period: [January 2024]  │
├────────────────┬────────────────┬────────────────┬──────────────────┤
│ Matched        │ Unmatched      │ Pending        │ Discrepancies    │
│ 14,523 (98.2%)│ 87 (0.6%)      │ 178 (1.2%)     │ 12 (INR 4,200) │
│ ✅ Healthy     │ ⚠️ Review      │ ⏳ Normal       │ ❌ Action Req   │
├────────────────┴────────────────┴────────────────┴──────────────────┤
│                                                                      │
│ ┌─────────────────────────────────────────────────────────────────┐ │
│ │ Settlement Timeline                                              │ │
│ │                                                                   │ │
│ │ Jan 15 ─── Razorpay: INR 12.3L ✅ Reconciled                   │ │
│ │ Jan 15 ─── Cashfree: INR 5.8L  ✅ Reconciled                   │ │
│ │ Jan 16 ─── Razorpay: INR 14.1L ⏳ Pending Reconciliation       │ │
│ │ Jan 16 ─── PayU: INR 3.2L      ⚠️ 3 Unmatched lines           │ │
│ │ Jan 17 ─── Expected: Razorpay INR ~15L                         │ │
│ └─────────────────────────────────────────────────────────────────┘ │
│                                                                      │
│ ┌──────────────────────────────┐ ┌───────────────────────────────┐  │
│ │ Unmatched Transactions       │ │ Discrepancy Details            │  │
│ │                              │ │                               │  │
│ │ Provider has, we don't:  45  │ │ Amount mismatch:     8        │  │
│ │ We have, provider doesn't:42 │ │ Fee mismatch:        3        │  │
│ │ Amount mismatch:         12  │ │ Missing in provider: 1        │  │
│ │                              │ │                               │  │
│ │ [View All →]                 │ │ Total: INR 4,200 net impact   │  │
│ └──────────────────────────────┘ └───────────────────────────────┘  │
│                                                                      │
│ ┌─────────────────────────────────────────────────────────────────┐ │
│ │ Reconciliation History (Trend)                                   │ │
│ │ [Line chart: match rate over time, target line at 99%]          │ │
│ │ Current 30-day avg: 98.2% | Target: 99.5%                      │ │
│ └─────────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────┘
```

### 5.3 Actions Available

| Action | Description |
|--------|-------------|
| Force Match | Manually match a provider transaction to a PAYOS payment |
| Create Adjustment | Create an adjustment entry for a discrepancy |
| Escalate | Escalate unresolved discrepancy to provider |
| Export | Export reconciliation report (CSV, PDF) |
| Run Reconciliation | Trigger manual reconciliation run |

---

## 6. AI Intelligence Dashboard

### 6.1 Target Users
Payments Operations, Product, Engineering Lead

### 6.2 Layout

```
┌─────────────────────────────────────────────────────────────────────┐
│ AI Intelligence Dashboard                                            │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│ ┌─────────────────────────────────────────────────────────────────┐ │
│ │ ACTIVE RECOMMENDATIONS                                    [3]    │ │
│ │                                                                   │ │
│ │ ┌─────────────────────────────────────────────────────────────┐ │ │
│ │ │ 🔴 HIGH PRIORITY                                            │ │ │
│ │ │                                                              │ │ │
│ │ │ Problem:  Razorpay UPI success rate dropped 12% (last 2h)  │ │ │
│ │ │ Cause:    Provider infrastructure degradation (confidence:   │ │ │
│ │ │           89%) - error pattern matches previous incidents   │ │ │
│ │ │ Action:   Reduce Razorpay UPI weight from 60% to 25%       │ │ │
│ │ │ Effect:   Recover ~INR 4.2L/hour in failed payments        │ │ │
│ │ │ Confidence: 89%                                             │ │ │
│ │ │                                                              │ │ │
│ │ │ [✅ Approve] [❌ Dismiss] [📝 Modify] [🔍 Details]         │ │ │
│ │ └─────────────────────────────────────────────────────────────┘ │ │
│ │                                                                   │ │
│ │ ┌─────────────────────────────────────────────────────────────┐ │ │
│ │ │ 🟡 MEDIUM PRIORITY                                          │ │ │
│ │ │                                                              │ │ │
│ │ │ Problem:  Card success rate for Merchant XYZ is 8% below    │ │ │
│ │ │           platform average                                   │ │ │
│ │ │ Cause:    Merchant sending high proportion of international │ │ │
│ │ │           cards to domestic-only provider account            │ │ │
│ │ │ Action:   Route international cards to Stripe connector     │ │ │
│ │ │ Effect:   +5% success rate for this merchant               │ │ │
│ │ │ Confidence: 76%                                             │ │ │
│ │ │                                                              │ │ │
│ │ │ [✅ Approve] [❌ Dismiss] [📝 Modify] [🔍 Details]         │ │ │
│ │ └─────────────────────────────────────────────────────────────┘ │ │
│ └─────────────────────────────────────────────────────────────────┘ │
│                                                                      │
│ ┌──────────────────────────────┐ ┌───────────────────────────────┐  │
│ │ AI Decision History          │ │ Model Performance             │  │
│ │                              │ │                               │  │
│ │ Approved:   45 (last 7d)    │ │ Success prediction accuracy:  │  │
│ │ Dismissed:   8              │ │ 91.3% (target: 90%)           │  │
│ │ Auto-executed: 12           │ │                               │  │
│ │ Rolled back: 1              │ │ Routing optimizer lift:       │  │
│ │                              │ │ +2.1% success rate            │  │
│ │ Positive impact: INR 23L    │ │                               │  │
│ │ saved in last 30 days       │ │ Fraud detection accuracy:     │  │
│ └──────────────────────────────┘ │ 98.7% (0.3% false positive)  │  │
│                                   └───────────────────────────────┘  │
│                                                                      │
│ ┌─────────────────────────────────────────────────────────────────┐ │
│ │ Predictive Insights                                              │ │
│ │                                                                   │ │
│ │ • Razorpay likely to hit rate limit in ~2 hours at current pace │ │
│ │ • Settlement from Cashfree expected late (pattern: 3rd time)    │ │
│ │ • Merchant ABC approaching daily volume limit (87% used)        │ │
│ │ • Weekend traffic pattern suggests UPI volume +30% tomorrow     │ │
│ └─────────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 7. Dashboard Technical Architecture

### 7.1 Frontend Stack

- **Framework:** Next.js 14 (App Router)
- **UI Components:** Shadcn/ui + Tailwind CSS
- **Charts:** Recharts (time series), Tremor (metrics cards)
- **Tables:** TanStack Table (sorting, filtering, pagination)
- **State:** TanStack Query (server state), Zustand (client state)
- **Real-time:** WebSocket for live metric updates
- **Auth:** NextAuth.js with OAuth 2.0

### 7.2 Data Flow

```
Dashboard (Browser)
    │
    ▼
BFF API Routes (Next.js API)
    │
    ├── Real-time metrics → Redis (cached aggregations)
    ├── Transaction queries → PostgreSQL (read replica)
    ├── Analytics/trends → ClickHouse
    └── Live updates → WebSocket → Kafka consumer
```

### 7.3 Performance Requirements

| View | Load Time | Data Freshness |
|------|-----------|----------------|
| Executive Dashboard | < 2 seconds | 1-minute lag |
| Transaction List | < 1 second | Real-time |
| Transaction Detail | < 500ms | Real-time |
| Routing Dashboard | < 2 seconds | 5-minute aggregations |
| Reconciliation | < 3 seconds | Hourly updates |
| AI Intelligence | < 2 seconds | 1-minute lag |

### 7.4 Access Control

| Role | Executive | Transactions | Routing | Reconciliation | AI |
|------|-----------|-------------|---------|----------------|-----|
| Owner | Full | Full | Full | Full | Full |
| Admin | Full | Full | Full | Full | Full |
| Developer | Limited | Full | View | View | View |
| Analyst | Full | View | View | Full | View |
| Support | None | View (own merchants) | None | None | None |
