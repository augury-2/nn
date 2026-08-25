# SupportNex Operations Manual

> **Company:** SupportNex  
> **Product:** AI Support Agents for B2B SaaS  
> **Tagline:** AI support agents that work alongside your team.  
> **Founded:** August 2026  
> **Version:** 1.0

---

## Table of Contents

1. [Business Overview](#1-business-overview)
2. [Tools & Commands Reference](#2-tools--commands-reference)
3. [Daily Operating Rhythm](#3-daily-operating-rhythm)
4. [Sales Playbook](#4-sales-playbook)
5. [Client Delivery Playbook](#5-client-delivery-playbook)
6. [Pricing Guide](#6-pricing-guide)
7. [Technical Stack](#7-technical-stack)
8. [Growth Milestones](#8-growth-milestones)
9. [Rules & Principles](#9-rules--principles)

---

## 1. Business Overview

### What We Sell

A deployed AI support agent for B2B SaaS companies that:
- Classifies incoming support tickets by intent, urgency, and sentiment
- Retrieves approved answers from the client's own knowledge base
- Generates responses with confidence scoring
- Auto-resolves high-confidence tickets (≥85%)
- Drafts responses for human approval (60–84%)
- Escalates to humans immediately (<60% or restricted actions)

### Who We Sell To

**Ideal Customer Profile:**
- B2B SaaS company
- 20–200 employees
- $2M–$50M revenue
- 100+ support tickets/week
- Uses Zendesk, Intercom, HubSpot, Freshdesk, Help Scout, or email
- English-speaking markets (US, UK, Canada, Australia, EU)
- Has existing help center or documentation

**Primary Buyers (ranked):**
1. Head of Customer Success / VP CS
2. Founder/CEO (20–80 person companies)
3. COO / Head of Operations
4. CTO

### What We Charge

| Component | Range | First 3 Clients |
|-----------|-------|-----------------|
| Setup fee | $2,500–$5,000 | $2,500–$3,500 (case study pricing) |
| Monthly management | $750–$2,000 | $750–$1,250 |
| Payment terms | 50% upfront, 50% on deployment | Same |
| Contract | Month-to-month after 30-day eval | Same |

### How We Deliver

14-day sprint: Audit → Knowledge Prep → Build → Test → Integrate → Deploy → Measure

---

## 2. Tools & Commands Reference

All tools are in the `tools/` directory. Run from the project root.

### Prospect Tracker
```bash
python3 tools/prospects.py add              # Interactive add
python3 tools/prospects.py add-quick "Company" "Name" "Title" "linkedin_url"
python3 tools/prospects.py list             # All prospects
python3 tools/prospects.py list contacted   # Filter by status
python3 tools/prospects.py status           # Pipeline summary
python3 tools/prospects.py follow-up        # Due today
python3 tools/prospects.py update P-001     # Update a prospect
python3 tools/prospects.py search "query"   # Search
python3 tools/prospects.py metrics          # Conversion funnel
python3 tools/prospects.py export           # Export report
```

### ROI Calculator
```bash
python3 tools/roi_calculator.py             # Interactive (use on calls)
python3 tools/roi_calculator.py --example   # Demo output
```

### Proposal Generator
```bash
python3 tools/proposal_generator.py             # Interactive
python3 tools/proposal_generator.py --example   # Example proposal
```
Output: Markdown file in `data/` → convert to PDF via pandoc, Google Docs, or Notion.

### Outreach Generator
```bash
python3 tools/outreach_generator.py                              # Interactive
python3 tools/outreach_generator.py --example                    # All messages for example prospect
python3 tools/outreach_generator.py all "Company" "Name" "Title" "signal"
python3 tools/outreach_generator.py linkedin "Company" "Name" "Title" "signal"
python3 tools/outreach_generator.py email "Company" "Name" "Title" "signal"
```

### Founder Dashboard
```bash
python3 tools/dashboard.py              # Full dashboard view
python3 tools/dashboard.py log          # Log today's activity
python3 tools/dashboard.py week         # Weekly review
python3 tools/dashboard.py revenue      # Add/view revenue
```

### AI Support Agent Demo
```bash
cd /path/to/supportnex
python3 run_demo.py                     # Full demo (no API key needed)
python3 demo_simple.py                  # Lightweight demo (needs OPENAI_API_KEY)
python3 demo.py                         # Rich demo (needs OPENAI_API_KEY + chromadb)
```

---

## 3. Daily Operating Rhythm

### Morning Block (9:00–12:00)

| Time | Activity | Tool |
|------|----------|------|
| 9:00–9:15 | Check dashboard, review follow-ups due | `dashboard.py` |
| 9:15–9:45 | Respond to all overnight replies (email + LinkedIn) | — |
| 9:45–10:15 | Research 6–8 new prospects | `prospects.py add-quick` |
| 10:15–11:00 | Send 10–15 personalized outreach messages | `outreach_generator.py` |
| 11:00–12:00 | Discovery calls (if any booked) | Call script (below) |

### Afternoon Block (14:00–17:30)

| Time | Activity | Tool |
|------|----------|------|
| 14:00–16:00 | Client delivery work (build/test/deploy) | Agent code |
| 16:00–16:30 | Follow-up on earlier outreach (Day 3/5/7 cadence) | `prospects.py follow-up` |
| 16:30–17:00 | LinkedIn: 1 post + 5 comments on ICP content | — |
| 17:00–17:30 | Log activity + end-of-day review | `dashboard.py log` |

### Non-Negotiable Daily Minimums

- [ ] 10+ outreach messages sent
- [ ] All replies responded to within 4 hours
- [ ] 5+ LinkedIn comments on ICP posts
- [ ] 30 minutes prospect research
- [ ] Tracking sheet updated
- [ ] Dashboard logged at end of day

---

## 4. Sales Playbook

### Prospecting Sources (ranked by quality)

1. **LinkedIn People Search** — "VP Customer Success" / "Head of Support" at SaaS, 11–200 employees
2. **G2/Capterra** — Browse SaaS categories, find mid-market tools
3. **Job Postings** — Companies hiring support roles = active pain signal
4. **Crunchbase** — Recently funded (Series A/B) SaaS companies
5. **Product Hunt** — Products launched 6–18 months ago that have grown
6. **Communities** — SaaStr, Indie Hackers, r/SaaS, CS Slack groups
7. **BuiltWith** — Companies using Intercom/Zendesk (proves support operation exists)

### Outreach Sequence

| Day | Channel | Action |
|-----|---------|--------|
| 1 | LinkedIn | Send connection request |
| 1 | Email | Send Email #1 (if email known) |
| 2–3 | LinkedIn | After accepted → send Message #1 |
| 4 | Email | Follow-up #1 |
| 5–6 | LinkedIn | Follow-up #1 (if no reply to Message #1) |
| 9 | Email | Follow-up #2 (value-add) |
| 11–12 | LinkedIn | Follow-up #2 (final) |
| 15 | Email | Breakup email |

### Discovery Call Structure (20 minutes)

1. **Opening** (2 min) — Set agenda, build rapport
2. **Pain Discovery** (8 min) — Ask about volume, categories, repetitive %, tools, pain
3. **Quantification** (3 min) — Do live ROI math with their numbers
4. **Solution Overview** (4 min) — Connect to their specific stated pain
5. **Objections** (2 min) — Surface concerns proactively
6. **Close** (1 min) — Propose sending proposal within 24–48 hours

### Qualification Criteria (need 4/5 to proceed)

- [ ] **Budget** — Can spend $2,500–$5,000 setup + $750–$2K/month
- [ ] **Authority** — Person can make or influence the decision
- [ ] **Need** — 100+ tickets/week with meaningful repetitive volume
- [ ] **Timing** — Wants to solve in 30–60 days
- [ ] **Fit** — B2B SaaS, standard tooling, documentation exists

### After the Call

1. Send follow-up email within 1 hour (recap + next steps)
2. Generate proposal within 24–48 hours (`proposal_generator.py`)
3. Send proposal as PDF attachment
4. Follow up Day 3 if no response
5. Follow up Day 7 (final)
6. Update prospect status (`prospects.py update P-XXX`)

---

## 5. Client Delivery Playbook

### Pre-Kickoff Checklist

After client signs and pays 50% deposit:
- [ ] Send welcome email with access requirements
- [ ] Client provides: support tool API access + ticket export + KB link
- [ ] Schedule 45-min kickoff call

### 14-Day Delivery Timeline

| Day | Phase | Your Work | Client Time |
|-----|-------|-----------|-------------|
| 1 | Kickoff + Data | Call + ticket analysis | 45 min |
| 2 | Deep Audit | Read 50–100 tickets, map patterns | 0 |
| 3 | Knowledge Prep | Structure docs for vector retrieval | 0 (async gap list) |
| 4 | Configuration | Client-specific prompts + rules | 0 |
| 5 | Build | Complete pipeline end-to-end | 0 |
| 6 | Testing | Batch eval on 50–100 historical tickets | 0 |
| 7 | Integration | Connect to their support tool API | ~15 min (approve perms) |
| 8 | Iteration | Fix issues from Day 6 testing | 0 |
| 9 | Escalation | Build routing rules | ~10 min (confirm routing) |
| 10 | Review | 30-min client demo call | 30 min |
| 11 | Corrections | Apply Day 10 feedback + prod prep | 0 |
| 12 | Shadow | Run on live tickets without responding | 0 |
| 13 | Deploy | Enable draft mode, brief support team | 15 min |
| 14 | Handover | Metrics + dashboard + final invoice | 20 min |

**Total client time:** ~4–5 hours over 14 days  
**Your time per deployment:** ~50 hours (drops to ~35 after 3rd client)

### Success Metrics (First 30 Days)

| Metric | Target |
|--------|--------|
| Automation rate (resolve + draft) | 40–60% of repetitive tickets |
| Response accuracy | ≥ 90% |
| Escalation appropriateness | < 5% unnecessary |
| Average AI response time | < 60 seconds |
| False confidence rate | < 3% |

### Monthly Client Management

- Weekly 15-min check-in (first month)
- Monthly performance report
- Tune thresholds based on data
- Add knowledge for new ticket types
- Expand automation scope quarterly

---

## 6. Pricing Guide

### Determining Price for a Specific Client

| Factor | → Lower ($2,500 / $750) | → Higher ($5,000 / $2,000) |
|--------|-------------------------|----------------------------|
| Ticket volume | < 200/week | 500+/week |
| Categories | 3–5 simple | 8+ with nuance |
| Knowledge base | Well-organized | Needs heavy prep |
| Integrations | Single channel | Multiple + CRM |
| Company size | 20–50 employees | 100–200 |
| Geography | Smaller markets | US enterprise |
| Complexity | Standard flows | Custom routing |

### First 3 Clients: Price Lower

Goal: case studies + testimonials > maximum revenue  
- Offer $2,500 setup + $1,000/month  
- Frame as "founding client" rate with case study agreement  
- Increase to standard pricing for client #4 onwards

### When to Raise Prices

- After 3 successful case studies
- When you're at capacity (turning away clients)
- When average deployment time drops below 35 hours
- When inbound leads exceed 50% of pipeline

---

## 7. Technical Stack

### Demo/Production Stack

| Component | Tool | Cost |
|-----------|------|------|
| Language | Python 3.11+ | Free |
| LLM (production) | OpenAI GPT-4o-mini / GPT-4o | $0.15–$10/1M tokens |
| Vector store | ChromaDB (local) or Pinecone (hosted) | Free / $70/mo |
| Embeddings | text-embedding-3-small | $0.02/1M tokens |
| Deployment | Railway / Render | $5–$20/mo |
| Monitoring | Error alerting via email | Free |
| Demo mode | mock_agent.py (no API needed) | Free |

### Per-Client Cost

| Item | Monthly Cost |
|------|-------------|
| LLM API (~5,000 tickets × $0.004) | ~$20–$80 |
| Hosting | ~$10–$30 |
| Monitoring | ~$5 |
| **Total per client** | **$35–$115/month** |

Charging $1,500/month with $75 cost = **95% gross margin per client**.

### Key Files

```
supportnex/
├── website/index.html          # Landing page
├── tools/
│   ├── prospects.py            # Prospect CRM
│   ├── roi_calculator.py       # ROI analysis
│   ├── proposal_generator.py   # Proposal creator
│   ├── outreach_generator.py   # Message templates
│   └── dashboard.py            # Founder metrics
├── data/                       # All generated data (CSV, JSON, reports)
├── knowledge_base/docs.json    # Sample KB for demos
├── config.py                   # Agent configuration
├── mock_agent.py               # Demo agent (no API key)
├── agent.py                    # Production agent (needs API key)
├── run_demo.py                 # Main demo script
├── requirements.txt            # Python dependencies
└── docs/OPERATIONS_MANUAL.md   # This file
```

---

## 8. Growth Milestones

### Phase 1: Validate (Month 1–2)

**Goal:** First paying client + first case study

| Target | How to Know You Hit It |
|--------|----------------------|
| First client signed | Deposit received |
| First deployment live | Agent processing real tickets |
| First case study | Measurable results after 30 days |
| 3 clients total | Repeatable sales process |

**Key risk:** Zero replies to outreach → Fix messaging, not volume.

### Phase 2: Repeat (Month 2–6)

**Goal:** Prove the process works repeatedly

| Target | Metric |
|--------|--------|
| 5–10 clients | Pipeline flowing consistently |
| $5K–$12K MRR | Recurring revenue covering costs + salary draw |
| 30-day delivery time → 14 days | Templates and frameworks reusable |
| First hire | Junior builder or VA |
| 3+ case studies | Social proof for inbound |

**Key risk:** Staying a custom service forever → Actively document repeating patterns.

### Phase 3: Scale (Month 6–18)

**Goal:** Systematize and grow beyond solo capacity

| Target | Metric |
|--------|--------|
| 15–30 clients | Small team handling delivery |
| $15K–$50K MRR | Multiple people on payroll |
| 50%+ inbound | Content + referrals working |
| Productized offerings | "Agent packs" with minimal customization |
| Price increase | New clients at premium pricing |

**Key risk:** Hiring wrong → Use contractors first, convert after 60 days.

### Phase 4: Productize (Month 18–48)

**Goal:** Self-serve platform

| Target | Metric |
|--------|--------|
| 100+ clients | Mix of service + platform |
| $100K+ MRR | SaaS revenue growing |
| Platform MVP | Companies deploy agents themselves |
| Choose verticals | 2–3 industries to dominate |
| Raise funding (optional) | If platform needs acceleration |

---

## 9. Rules & Principles

### Business Rules

1. **Never claim results you haven't delivered.** No fabricated case studies.
2. **Never promise > 60% automation upfront.** Use 40% conservative in proposals.
3. **Always start in draft mode.** Human approves for first 14+ days.
4. **Never auto-handle restricted actions.** Refunds, deletions, legal = always human.
5. **Revenue first, product second.** Don't build platform before proving service.
6. **Price for value, not hours.** The client pays for outcomes.
7. **Fire bad-fit clients.** Not everyone is worth serving. Protect your time.
8. **Document everything.** Every deployment creates a reusable template.

### Sales Rules

1. **Lead with their situation, not your product.** First sentence = about them.
2. **End messages with a question.** Questions create replies; pitches create ignores.
3. **Never send more than 5 sentences cold.** Nobody reads walls from strangers.
4. **Respond to every reply within 4 hours.** Speed = trust.
5. **Never end a call without a next action.** "Let me know" is not a next action.
6. **Disqualify fast.** 3/5 qualification criteria = don't pursue.
7. **Ask for referrals after every successful deployment.**

### Delivery Rules

1. **Under-promise, over-deliver.** Quote 40%; deliver 50%.
2. **The agent only answers from approved docs.** Never general internet knowledge.
3. **Confidence thresholds are non-negotiable.** Uncertain = escalate.
4. **Test against real tickets before going live.** 50–100 minimum.
5. **Shadow mode before draft mode before auto mode.** Always.
6. **Weekly reports for every client.** Even when things are going well.
7. **Fix errors within 24 hours.** Client trust depends on response speed.

### Personal Rules

1. **10 outreach messages per day. No exceptions.** Revenue depends on pipeline.
2. **Don't spend > 5 min researching one prospect.** Diminishing returns.
3. **Don't build features nobody asked for.** Solve stated problems.
4. **Don't chase every market.** B2B SaaS support only. Focus wins.
5. **Review dashboard every morning.** Start with data, not feelings.
6. **Log activity every evening.** What gets measured gets done.
7. **Rest on Sundays.** Burnout kills more startups than competition.

---

## Quick Reference Card

```
DAILY: 10 outreach → respond → research → delivery → log
WEEKLY: 100 outreach → 5-10 replies → 3 calls → 1 proposal → review
MONTHLY: 2-3 clients signed → 1 deployed → 1 case study → $5K+ MRR

PRICING: $2,500-$5,000 setup + $750-$2,000/month
DELIVERY: 14 days, 50 hours your time, 5 hours client time
TARGET: 40-60% automation, <3% error, <60 second response

SELL → DELIVER → LEARN → STANDARDIZE → PRODUCTIZE → SCALE
```

---

*Last updated: August 25, 2026*
