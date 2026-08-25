#!/usr/bin/env python3
"""
SupportNex Founder Dashboard
===============================
Real-time view of all business metrics. Run daily (morning + evening).
Pulls data from prospects.csv and manual revenue tracking.

Usage:
    python3 tools/dashboard.py           - Show full dashboard
    python3 tools/dashboard.py log       - Log today's activity (daily check-in)
    python3 tools/dashboard.py week      - Weekly review summary
    python3 tools/dashboard.py revenue   - Add/view revenue entries
"""

import csv
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent / "data"
PROSPECTS_FILE = DATA_DIR / "prospects.csv"
ACTIVITY_FILE = DATA_DIR / "daily_activity.json"
REVENUE_FILE = DATA_DIR / "revenue.json"


def load_prospects() -> list[dict]:
    if not PROSPECTS_FILE.exists():
        return []
    with open(PROSPECTS_FILE, "r", newline="") as f:
        return list(csv.DictReader(f))


def load_activity() -> list[dict]:
    if not ACTIVITY_FILE.exists():
        return []
    with open(ACTIVITY_FILE, "r") as f:
        return json.load(f)


def save_activity(entries: list[dict]):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with open(ACTIVITY_FILE, "w") as f:
        json.dump(entries, f, indent=2)


def load_revenue() -> list[dict]:
    if not REVENUE_FILE.exists():
        return []
    with open(REVENUE_FILE, "r") as f:
        return json.load(f)


def save_revenue(entries: list[dict]):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with open(REVENUE_FILE, "w") as f:
        json.dump(entries, f, indent=2)


def cmd_dashboard():
    """Display the full founder dashboard."""
    prospects = load_prospects()
    activity = load_activity()
    revenue = load_revenue()
    today = datetime.now().strftime("%Y-%m-%d")
    week_ago = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")

    print()
    print("╔══════════════════════════════════════════════════════════════════════╗")
    print("║            SupportNex Founder Dashboard                             ║")
    print(f"║            {datetime.now().strftime('%A, %B %d, %Y  %H:%M')}                     ║")
    print("╚══════════════════════════════════════════════════════════════════════╝")

    # ── PIPELINE ──
    print("\n┌─────────────────────────────────────────────────────────────────────┐")
    print("│  📊 PIPELINE                                                         │")
    print("├─────────────────────────────────────────────────────────────────────┤")

    status_counts = {}
    for p in prospects:
        status_counts[p.get("status", "unknown")] = status_counts.get(p.get("status", "unknown"), 0) + 1

    pipeline_stages = [
        ("new", "🆕"),
        ("contacted", "📤"),
        ("replied", "💬"),
        ("call_booked", "📅"),
        ("call_done", "✅"),
        ("proposal_sent", "📄"),
        ("negotiating", "🤝"),
        ("won", "🏆"),
    ]

    total = len(prospects)
    active = sum(status_counts.get(s, 0) for s, _ in pipeline_stages[1:7])

    line = "│  "
    for status, icon in pipeline_stages:
        count = status_counts.get(status, 0)
        if count > 0:
            line += f"{icon}{count} → "
    line = line.rstrip(" → ")
    print(f"{line:<72}│")

    print(f"│{'':72}│")
    print(f"│  Total prospects: {total:<10} Active pipeline: {active:<10} Won: {status_counts.get('won', 0):<10}│")
    lost = status_counts.get("lost", 0) + status_counts.get("not_a_fit", 0)
    nurture = status_counts.get("nurture", 0)
    print(f"│  Lost/Not fit: {lost:<12} Nurture: {nurture:<10}                       │")
    print("└─────────────────────────────────────────────────────────────────────┘")

    # ── REVENUE ──
    print("\n┌─────────────────────────────────────────────────────────────────────┐")
    print("│  💰 REVENUE                                                          │")
    print("├─────────────────────────────────────────────────────────────────────┤")

    total_setup = sum(r.get("setup", 0) for r in revenue)
    total_collected = sum(r.get("amount", 0) for r in revenue)

    # Calculate MRR from won clients
    won_prospects = [p for p in prospects if p.get("status") == "won" and p.get("deal_value")]
    mrr = sum(float(p["deal_value"]) for p in won_prospects)

    # This month's revenue
    this_month = datetime.now().strftime("%Y-%m")
    month_revenue = sum(r.get("amount", 0) for r in revenue if r.get("date", "").startswith(this_month))

    print(f"│  MRR (from won deals):    ${mrr:>10,.0f}                               │")
    print(f"│  ARR (annualized):        ${mrr*12:>10,.0f}                               │")
    print(f"│  This month collected:    ${month_revenue:>10,.0f}                               │")
    print(f"│  Total collected (all):   ${total_collected:>10,.0f}                               │")
    print("└─────────────────────────────────────────────────────────────────────┘")

    # ── CONVERSION METRICS ──
    print("\n┌─────────────────────────────────────────────────────────────────────┐")
    print("│  📈 CONVERSION FUNNEL                                                │")
    print("├─────────────────────────────────────────────────────────────────────┤")

    contacted = sum(1 for p in prospects if p.get("first_contact_date"))
    replied = sum(1 for p in prospects if p["status"] in ("replied", "call_booked", "call_done", "proposal_sent", "negotiating", "won"))
    calls = sum(1 for p in prospects if p["status"] in ("call_done", "proposal_sent", "negotiating", "won"))
    proposals = sum(1 for p in prospects if p["status"] in ("proposal_sent", "negotiating", "won"))
    won_count = status_counts.get("won", 0)

    def rate(num, denom):
        return f"{num/denom*100:.0f}%" if denom > 0 else "—"

    print(f"│  Prospects → Contacted:   {contacted}/{total}  ({rate(contacted, total)})                        │")
    print(f"│  Contacted → Replied:     {replied}/{contacted}  ({rate(replied, contacted)})                        │")
    print(f"│  Replied → Call:          {calls}/{replied}  ({rate(calls, replied)})                        │")
    print(f"│  Call → Proposal:         {proposals}/{calls}  ({rate(proposals, calls)})                        │")
    print(f"│  Proposal → Won:          {won_count}/{proposals}  ({rate(won_count, proposals)})                        │")
    print("└─────────────────────────────────────────────────────────────────────┘")

    # ── TODAY'S ACTIVITY ──
    print("\n┌─────────────────────────────────────────────────────────────────────┐")
    print("│  🎯 TODAY'S ACTIVITY                                                 │")
    print("├─────────────────────────────────────────────────────────────────────┤")

    today_entry = next((a for a in activity if a.get("date") == today), None)
    if today_entry:
        print(f"│  Outreach sent:      {today_entry.get('outreach', 0):<10}                              │")
        print(f"│  Replies received:   {today_entry.get('replies', 0):<10}                              │")
        print(f"│  Calls taken:        {today_entry.get('calls', 0):<10}                              │")
        print(f"│  Proposals sent:     {today_entry.get('proposals', 0):<10}                              │")
        print(f"│  LinkedIn posts:     {today_entry.get('posts', 0):<10}                              │")
        print(f"│  Hours worked:       {today_entry.get('hours', 0):<10}                              │")
    else:
        print(f"│  No activity logged today. Run: dashboard.py log                    │")
    print("└─────────────────────────────────────────────────────────────────────┘")

    # ── WEEKLY TOTALS ──
    print("\n┌─────────────────────────────────────────────────────────────────────┐")
    print("│  📅 THIS WEEK (Last 7 days)                                          │")
    print("├─────────────────────────────────────────────────────────────────────┤")

    week_entries = [a for a in activity if a.get("date", "") >= week_ago]
    w_outreach = sum(a.get("outreach", 0) for a in week_entries)
    w_replies = sum(a.get("replies", 0) for a in week_entries)
    w_calls = sum(a.get("calls", 0) for a in week_entries)
    w_proposals = sum(a.get("proposals", 0) for a in week_entries)

    print(f"│  Total outreach:     {w_outreach:<10}  (target: 100+)                    │")
    print(f"│  Total replies:      {w_replies:<10}  (target: 5-10)                     │")
    print(f"│  Total calls:        {w_calls:<10}  (target: 3-5)                      │")
    print(f"│  Total proposals:    {w_proposals:<10}  (target: 1-3)                      │")
    print("└─────────────────────────────────────────────────────────────────────┘")

    # ── ACTION ITEMS ──
    print("\n┌─────────────────────────────────────────────────────────────────────┐")
    print("│  ⚡ ACTION ITEMS                                                     │")
    print("├─────────────────────────────────────────────────────────────────────┤")

    # Follow-ups due
    due = [p for p in prospects
           if p.get("next_action_date") and p["next_action_date"] <= today
           and p["status"] not in ("won", "lost", "not_a_fit")]
    
    if due:
        print(f"│  ⚠️  {len(due)} follow-up(s) due today:                                    │")
        for p in due[:5]:
            line = f"│     • {p['company']}: {p['next_action'][:40]}"
            print(f"{line:<72}│")
    else:
        print(f"│  ✅ No overdue follow-ups                                            │")

    # Priorities
    print(f"│{'':72}│")
    if not today_entry:
        print(f"│  📝 Log today's activity:  python3 tools/dashboard.py log            │")
    if w_outreach < 50:
        print(f"│  📤 Outreach below target — send more messages today                 │")
    if nurture > 5:
        print(f"│  🔄 {nurture} prospects in nurture — schedule monthly check-ins         │")

    print("└─────────────────────────────────────────────────────────────────────┘")
    print()


def cmd_log():
    """Log today's activity."""
    today = datetime.now().strftime("%Y-%m-%d")
    activity = load_activity()

    # Check if today already has an entry
    existing = next((a for a in activity if a.get("date") == today), None)

    print(f"\n{'='*50}")
    print(f"  Daily Activity Log — {today}")
    if existing:
        print(f"  (Updating existing entry)")
    print(f"{'='*50}\n")

    def get_int(prompt, default=0):
        val = input(f"  {prompt} [{default}]: ").strip()
        return int(val) if val else default

    entry = {
        "date": today,
        "outreach": get_int("Outreach messages sent", existing.get("outreach", 0) if existing else 0),
        "replies": get_int("Replies received", existing.get("replies", 0) if existing else 0),
        "calls": get_int("Discovery calls taken", existing.get("calls", 0) if existing else 0),
        "proposals": get_int("Proposals sent", existing.get("proposals", 0) if existing else 0),
        "posts": get_int("LinkedIn posts/comments", existing.get("posts", 0) if existing else 0),
        "prospects_added": get_int("New prospects researched", existing.get("prospects_added", 0) if existing else 0),
        "hours": get_int("Hours worked", existing.get("hours", 0) if existing else 8),
        "note": input("  Key note for today (optional): ").strip() or (existing.get("note", "") if existing else ""),
        "logged_at": datetime.now().isoformat(),
    }

    if existing:
        activity = [a if a["date"] != today else entry for a in activity]
    else:
        activity.append(entry)

    save_activity(activity)

    print(f"\n  ✅ Activity logged for {today}")
    print(f"     Outreach: {entry['outreach']} | Replies: {entry['replies']} | Calls: {entry['calls']} | Proposals: {entry['proposals']}")

    # Quick feedback
    if entry["outreach"] >= 10:
        print(f"  🟢 Outreach target hit!")
    elif entry["outreach"] > 0:
        print(f"  🟡 Some outreach — aim for 10+ daily")
    else:
        print(f"  🔴 Zero outreach today — make it a priority tomorrow")
    print()


def cmd_week():
    """Weekly review."""
    activity = load_activity()
    prospects = load_prospects()

    # Last 7 days
    week_ago = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
    week_entries = [a for a in activity if a.get("date", "") >= week_ago]

    print(f"\n{'═'*60}")
    print(f"  📅 WEEKLY REVIEW — {week_ago} to {datetime.now().strftime('%Y-%m-%d')}")
    print(f"{'═'*60}\n")

    # Activity totals
    totals = {
        "outreach": sum(a.get("outreach", 0) for a in week_entries),
        "replies": sum(a.get("replies", 0) for a in week_entries),
        "calls": sum(a.get("calls", 0) for a in week_entries),
        "proposals": sum(a.get("proposals", 0) for a in week_entries),
        "posts": sum(a.get("posts", 0) for a in week_entries),
        "prospects_added": sum(a.get("prospects_added", 0) for a in week_entries),
        "hours": sum(a.get("hours", 0) for a in week_entries),
        "days_logged": len(week_entries),
    }

    targets = {"outreach": 100, "replies": 8, "calls": 3, "proposals": 2, "posts": 4}

    print("  ACTIVITY vs TARGETS")
    print(f"  {'─'*50}")
    for key in ["outreach", "replies", "calls", "proposals", "posts"]:
        actual = totals[key]
        target = targets[key]
        pct = actual / target * 100 if target > 0 else 0
        bar = "█" * min(int(pct / 5), 20) + "░" * max(0, 20 - min(int(pct / 5), 20))
        status = "✅" if pct >= 100 else "🟡" if pct >= 50 else "🔴"
        print(f"  {status} {key:<14} {actual:>4} / {target:<4}  [{bar}] {pct:.0f}%")

    print(f"\n  Days logged: {totals['days_logged']}/7")
    print(f"  Hours worked: {totals['hours']}")
    if totals["days_logged"] > 0:
        print(f"  Avg outreach/day: {totals['outreach'] / totals['days_logged']:.1f}")

    # Conversion this week
    print(f"\n  CONVERSION THIS WEEK")
    print(f"  {'─'*50}")
    if totals["outreach"] > 0:
        print(f"  Reply rate:     {totals['replies']}/{totals['outreach']} = {totals['replies']/totals['outreach']*100:.1f}%")
    if totals["replies"] > 0:
        print(f"  Call rate:      {totals['calls']}/{totals['replies']} = {totals['calls']/totals['replies']*100:.0f}%")
    if totals["calls"] > 0:
        print(f"  Proposal rate:  {totals['proposals']}/{totals['calls']} = {totals['proposals']/totals['calls']*100:.0f}%")

    # 5 key questions
    print(f"\n  WEEKLY REFLECTION (answer honestly)")
    print(f"  {'─'*50}")
    print(f"  1. What was my #1 revenue-producing activity?")
    print(f"  2. What took time but produced nothing?")
    print(f"  3. Are conversations converting to calls? (target >50%)")
    print(f"  4. Are calls converting to proposals? (target >40%)")
    print(f"  5. What is the single biggest bottleneck right now?")
    print()


def cmd_revenue():
    """Add or view revenue entries."""
    revenue = load_revenue()

    print(f"\n{'='*50}")
    print(f"  Revenue Tracker")
    print(f"{'='*50}")

    if revenue:
        print(f"\n  Recent entries:")
        for r in revenue[-10:]:
            print(f"    {r['date']} | {r['client']:<20} | ${r['amount']:>8,.0f} | {r['type']}")
        total = sum(r["amount"] for r in revenue)
        print(f"\n  Total collected: ${total:,.0f}")

    print(f"\n  Add new entry?")
    add = input("  (y/n) [n]: ").strip().lower()
    if add != "y":
        return

    entry = {
        "date": input(f"  Date [{datetime.now().strftime('%Y-%m-%d')}]: ").strip() or datetime.now().strftime("%Y-%m-%d"),
        "client": input("  Client name: ").strip(),
        "amount": float(input("  Amount ($): ").strip() or "0"),
        "type": input("  Type (setup/monthly/other) [monthly]: ").strip() or "monthly",
        "notes": input("  Notes: ").strip(),
    }

    revenue.append(entry)
    save_revenue(revenue)
    print(f"\n  ✅ Revenue entry added: ${entry['amount']:,.0f} from {entry['client']}")


def main():
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    if len(sys.argv) < 2:
        cmd_dashboard()
        return

    command = sys.argv[1].lower()
    if command == "log":
        cmd_log()
    elif command == "week":
        cmd_week()
    elif command == "revenue":
        cmd_revenue()
    else:
        print(f"Unknown command: {command}")
        print("Usage: dashboard.py [log|week|revenue]")


if __name__ == "__main__":
    main()
