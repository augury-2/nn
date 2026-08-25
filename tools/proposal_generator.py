#!/usr/bin/env python3
"""
SupportNex Proposal Generator
================================
Generates a complete, professional proposal from client discovery data.
Outputs a Markdown file ready to convert to PDF (via pandoc, Notion export, or Google Docs paste).

Usage:
    python3 tools/proposal_generator.py              - Interactive mode
    python3 tools/proposal_generator.py --example    - Generate example proposal
"""

import sys
import json
from datetime import datetime, timedelta
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent / "data"


def get_input(prompt: str, default: str = "") -> str:
    d = f" [{default}]" if default else ""
    val = input(f"  {prompt}{d}: ").strip()
    return val if val else default


def get_number(prompt: str, default: float = 0) -> float:
    while True:
        val = get_input(prompt, str(default) if default else "")
        if not val:
            return default
        try:
            return float(val)
        except ValueError:
            print("    → Enter a number.")


def collect_client_data() -> dict:
    """Collect all client data interactively."""
    print("\n" + "=" * 60)
    print("  SupportNex Proposal Generator")
    print("  Fill in from discovery call notes")
    print("=" * 60)

    print("\n  --- CLIENT INFO ---")
    data = {
        "company": get_input("Company name"),
        "contact_name": get_input("Contact full name"),
        "contact_title": get_input("Contact title"),
        "contact_email": get_input("Contact email"),
        "date": datetime.now().strftime("%B %d, %Y"),
        "valid_days": 14,
    }

    print("\n  --- SUPPORT OPERATION ---")
    data["tickets_per_week"] = int(get_number("Tickets per week", 300))
    data["pct_repetitive"] = get_number("Estimated % repetitive", 50)
    data["support_team_size"] = int(get_number("Support team size", 4))
    data["support_tool"] = get_input("Support tool (Zendesk/Intercom/HubSpot/Freshdesk/HelpScout/email)", "Zendesk")
    data["top_categories"] = get_input("Top ticket categories (comma-separated)", "billing, account access, how-to, integrations")
    data["has_knowledge_base"] = get_input("Has knowledge base? (yes/partial/no)", "partial")
    data["main_pain"] = get_input("Main pain point (from their words)", "Team spending too much time on repetitive questions")
    data["avg_salary"] = get_number("Avg agent monthly salary (USD)", 5000)

    print("\n  --- PRICING ---")
    data["setup_fee"] = get_number("Setup fee ($)", 3500)
    data["monthly_fee"] = get_number("Monthly fee ($)", 1500)

    print("\n  --- SCOPE ---")
    data["deployment_mode"] = get_input("Deployment mode (draft/auto/mixed)", "draft")
    data["categories_count"] = int(get_number("Number of ticket categories to automate", 5))

    return data


def example_data() -> dict:
    """Return example client data for demonstration."""
    return {
        "company": "TaskFlow",
        "contact_name": "Sarah Chen",
        "contact_title": "VP Customer Success",
        "contact_email": "sarah@taskflow.io",
        "date": datetime.now().strftime("%B %d, %Y"),
        "valid_days": 14,
        "tickets_per_week": 350,
        "pct_repetitive": 50,
        "support_team_size": 5,
        "support_tool": "Intercom",
        "top_categories": "password resets, billing inquiries, integration setup, feature how-tos, plan upgrades",
        "has_knowledge_base": "partial",
        "main_pain": "Team spending majority of time on questions that already have documented answers, leaving less capacity for complex issues and proactive customer success work",
        "avg_salary": 5000,
        "setup_fee": 4000,
        "monthly_fee": 1500,
        "deployment_mode": "draft",
        "categories_count": 5,
    }


def calculate_economics(data: dict) -> dict:
    """Calculate key economic metrics for the proposal."""
    rep_per_week = data["tickets_per_week"] * (data["pct_repetitive"] / 100)
    rep_per_month = rep_per_week * 4.33
    hours_monthly = rep_per_month * (7 / 60)  # assume 7 min/ticket
    hourly_rate = (data["avg_salary"] * 1.3) / 160

    base_rate = 0.50
    tickets_automated = rep_per_month * base_rate
    hours_saved = hours_monthly * base_rate
    labor_savings = hours_monthly * hourly_rate * base_rate

    return {
        "rep_per_week": round(rep_per_week),
        "rep_per_month": round(rep_per_month),
        "hours_monthly": round(hours_monthly, 1),
        "tickets_automated": round(tickets_automated),
        "hours_saved_monthly": round(hours_saved, 1),
        "hours_saved_weekly": round(hours_saved / 4.33, 1),
        "labor_savings_monthly": round(labor_savings),
        "annual_supportnex": round(data["setup_fee"] + data["monthly_fee"] * 12),
        "annual_hire": round(data["avg_salary"] * 12 * 1.3),
    }


def generate_proposal(data: dict) -> str:
    """Generate the complete proposal as Markdown."""
    econ = calculate_economics(data)
    valid_until = (datetime.now() + timedelta(days=data["valid_days"])).strftime("%B %d, %Y")

    categories_list = "\n".join(f"- {cat.strip().capitalize()}" for cat in data["top_categories"].split(","))

    deployment_desc = {
        "draft": "Draft mode — all AI responses reviewed by your team before sending to customers",
        "auto": "Auto-resolve mode — high-confidence responses sent automatically, others drafted for review",
        "mixed": "Mixed mode — auto-resolve for specific categories, draft mode for others",
    }.get(data["deployment_mode"], "Draft mode initially")

    proposal = f"""# Proposal: AI Support Automation for {data['company']}

---

**Prepared for:** {data['contact_name']}, {data['contact_title']}  
**Company:** {data['company']}  
**Prepared by:** [Your Name], Founder — SupportNex  
**Date:** {data['date']}  
**Valid until:** {valid_until}

---

## Executive Summary

{data['company']} receives approximately **{data['tickets_per_week']} support tickets per week**, with an estimated **{data['pct_repetitive']:.0f}%** falling into repetitive categories — primarily {data['top_categories']}.

SupportNex proposes deploying an AI support agent that handles these routine requests using {data['company']}'s existing documentation as the source of truth. The system classifies incoming tickets, retrieves approved answers, generates responses, and either resolves automatically, drafts for team review, or escalates to a human.

**Expected outcome after 30 days:**

- 40–55% of repetitive tickets handled without human intervention
- Remaining repetitive tickets pre-drafted for one-click approval
- All complex, sensitive, or uncertain tickets escalated to humans with full context
- Measurable data on resolution rate, accuracy, and time saved

**Timeline:** 14 days from kickoff to live deployment  
**Investment:** ${data['setup_fee']:,.0f} setup + ${data['monthly_fee']:,.0f}/month ongoing

---

## Current Situation

Based on our conversation on {data['date']}, {data['company']}'s support operation includes:

| Dimension | Current State |
|-----------|--------------|
| Weekly ticket volume | ~{data['tickets_per_week']} tickets |
| Support team size | {data['support_team_size']} agents |
| Estimated repetitive % | {data['pct_repetitive']:.0f}% |
| Primary ticket categories | {data['top_categories']} |
| Support tool | {data['support_tool']} |
| Knowledge base | {data['has_knowledge_base'].capitalize()} |

**Key challenge:** {data['main_pain']}

---

## Proposed Solution

SupportNex will build and deploy a purpose-built AI support agent for {data['company']}. The agent will:

### 1. Classify incoming tickets
Automatically categorize each ticket by intent and assess urgency and sentiment.

### 2. Retrieve approved knowledge
Search {data['company']}'s documentation to find the relevant answer. The agent uses ONLY your approved content — it does not generate answers from general internet knowledge.

### 3. Generate and score responses
Draft a response based on retrieved knowledge, then assign a confidence score.

### 4. Make a resolution decision

| Confidence Level | Action |
|-----------------|--------|
| ≥ 85% | Resolve automatically (or draft, depending on deployment mode) |
| 60–84% | Draft for team review — approve with one click |
| < 60% | Escalate to human with full context |
| Restricted actions | Always escalate (refunds, deletions, security, legal) |

### 5. Provide analytics
Real-time dashboard showing tickets processed, resolution rate, escalation rate, accuracy, and time saved.

**Initial deployment mode:** {deployment_desc}

---

## Scope & Deliverables

| # | Deliverable | Description |
|---|-------------|-------------|
| 1 | Support workflow audit | Analysis of recent ticket sample to map categories and automation potential |
| 2 | Knowledge base preparation | Structure existing documentation for AI retrieval; identify and flag gaps |
| 3 | AI agent build | Classification, retrieval, response generation, confidence scoring, escalation |
| 4 | {data['support_tool']} integration | Connect agent to {data['company']}'s support workflow via API |
| 5 | Testing & validation | Test against 50–100 historical tickets; validate accuracy |
| 6 | Deployment | Go live ({data['deployment_mode']} mode) |
| 7 | Performance dashboard | Resolution, escalation, accuracy, and time saved metrics |
| 8 | 30-day optimization | Monitor, tune, and improve during first month |

**Ticket categories covered:** {data['categories_count']}

{categories_list}

---

## Implementation Timeline

| Days | Phase | Your Team's Time |
|------|-------|-----------------|
| 1–2 | Discovery & Access | ~2 hours (provide access, review categories) |
| 3–5 | Knowledge Preparation | ~1 hour (review gaps, approve KB structure) |
| 6–10 | Build & Test | None required |
| 11–12 | Integration & Review | ~1 hour (review demo, approve rules) |
| 13–14 | Deploy & Monitor | Ongoing light (team reviews drafts) |
| 15–44 | Optimization | 15 min/week check-ins |

**Total time from your team:** Approximately 4–5 hours across 14 days.

---

## Safety & Reliability

The AI agent operates within explicit boundaries:

**Will do:**
- Answer using only {data['company']}'s approved documentation
- Escalate when uncertain (below confidence threshold)
- Log every decision with reasoning
- Support immediate rollback to human-only

**Will NOT do:**
- Process refunds or financial changes
- Delete accounts or user data
- Make legal commitments
- Override security policies
- Respond when documentation is insufficient (escalates instead)

**Data handling:**
- Processed through enterprise-grade LLM APIs with data processing agreements
- No data used to train external models
- No data shared with other clients
- DPA available upon request

---

## Success Metrics

| Metric | Target | Measurement |
|--------|--------|-------------|
| Automation rate (resolve + draft) | 40–60% of repetitive tickets | Agent dashboard |
| Response accuracy | ≥ 90% correct | Team review + customer follow-up rate |
| Escalation appropriateness | < 5% unnecessary escalations | Team feedback |
| Response time (AI-handled) | < 60 seconds | System logs |
| False confidence rate | < 3% | Customer re-contact within 24 hrs |

**Performance guarantee:** If the system does not achieve 40%+ automation rate after 30 days of optimization, you may discontinue with no further obligation.

---

## Economic Value

Based on {data['company']}'s data (base scenario at 50% automation):

| Metric | Value |
|--------|-------|
| Repetitive tickets/month | ~{econ['rep_per_month']} |
| Tickets handled by AI/month | ~{econ['tickets_automated']} |
| Team hours freed/month | ~{econ['hours_saved_monthly']} hours |
| Team hours freed/week | ~{econ['hours_saved_weekly']} hours |
| Monthly labor savings | ~${econ['labor_savings_monthly']:,} |

**Comparison to hiring:**

| Option | Annual Cost |
|--------|------------|
| SupportNex (setup + 12 months) | ${econ['annual_supportnex']:,} |
| One additional support agent | ${econ['annual_hire']:,} |
| **Savings** | **${econ['annual_hire'] - econ['annual_supportnex']:,}/year** |

SupportNex handles equivalent workload at {round((1 - econ['annual_supportnex']/econ['annual_hire'])*100)}% lower cost — and goes live in 14 days vs. 60+ days to hire and onboard.

---

## Investment

| Component | Amount |
|-----------|--------|
| Setup fee | ${data['setup_fee']:,.0f} |
| Monthly management | ${data['monthly_fee']:,.0f}/month |
| **Year 1 total** | **${econ['annual_supportnex']:,.0f}** |

**Payment terms:**
- Setup: 50% on agreement (${data['setup_fee']/2:,.0f}), 50% on deployment (${data['setup_fee']/2:,.0f})
- Monthly: Invoiced monthly, payable within 15 days
- No long-term contract: cancel with 30 days' notice after initial 30-day evaluation

---

## Next Steps

1. **Review** this proposal — share with other stakeholders as needed
2. **Confirm** scope — let me know if adjustments are needed
3. **Sign & schedule** — upon agreement, we schedule kickoff (Day 1)
4. **Provide access** — {data['support_tool']} credentials and ticket sample on Day 1

**Questions?** Reply to this document or book a follow-up: [Calendar Link]

---

## Terms

**Assumptions:**
- {data['company']} provides timely access to systems and documentation
- A designated contact is available for approvals within 24 hours
- Knowledge base covers top ticket categories (gaps addressed during implementation)
- {data['support_tool']} has API access at current plan level

**Termination:** Either party may terminate monthly management with 30 days' notice after the 30-day evaluation. No termination fees.

**Confidentiality:** All {data['company']} data treated as confidential. Not shared externally or used beyond delivering this service.

---

*Prepared by SupportNex — AI support agents for B2B SaaS companies.*  
*founder@supportnex.com*
"""

    return proposal


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--example":
        data = example_data()
        print("\n  Using example data (TaskFlow)...")
    else:
        data = collect_client_data()

    proposal = generate_proposal(data)

    # Save to file
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    company_slug = data["company"].lower().replace(" ", "_").replace(".", "")
    filename = f"proposal_{company_slug}_{datetime.now().strftime('%Y%m%d')}.md"
    filepath = DATA_DIR / filename

    with open(filepath, "w") as f:
        f.write(proposal)

    print(f"\n  ✅ Proposal generated: {filepath}")
    print(f"  📄 {len(proposal.splitlines())} lines, ready to convert to PDF")
    print(f"\n  To convert to PDF:")
    print(f"    Option 1: pandoc {filepath} -o proposal.pdf")
    print(f"    Option 2: Paste into Google Docs → Export as PDF")
    print(f"    Option 3: Open in any Markdown editor → Print to PDF")
    print()

    # Also save the raw data for reference
    data_file = DATA_DIR / f"proposal_data_{company_slug}_{datetime.now().strftime('%Y%m%d')}.json"
    with open(data_file, "w") as f:
        json.dump(data, f, indent=2)


if __name__ == "__main__":
    main()
