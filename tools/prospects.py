#!/usr/bin/env python3
"""
SupportNex Prospect Tracking System
=====================================
A CLI tool to manage your sales pipeline. Tracks prospects from first contact
through to closed deal with all metadata needed for effective follow-up.

Usage:
    python3 tools/prospects.py add          - Add a new prospect
    python3 tools/prospects.py list         - List all prospects
    python3 tools/prospects.py status       - Pipeline summary
    python3 tools/prospects.py follow-up    - Show prospects needing follow-up today
    python3 tools/prospects.py update <id>  - Update a prospect's status
    python3 tools/prospects.py search <q>   - Search prospects
    python3 tools/prospects.py export       - Export pipeline report
"""

import csv
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent / "data"
PROSPECTS_FILE = DATA_DIR / "prospects.csv"

STATUSES = [
    "new",              # Added to list, not yet contacted
    "contacted",        # First outreach sent
    "replied",          # They responded
    "call_booked",      # Discovery call scheduled
    "call_done",        # Call completed
    "proposal_sent",    # Proposal delivered
    "negotiating",      # In discussion
    "won",              # Deal closed!
    "lost",             # Didn't close
    "not_a_fit",        # Disqualified
    "nurture",          # Not now, revisit later
]

CHANNELS = ["linkedin", "email", "referral", "inbound", "community", "other"]

CSV_HEADERS = [
    "id", "company", "website", "size", "funding", "support_tool",
    "contact_name", "contact_title", "contact_linkedin", "contact_email",
    "source", "signal", "channel", "status",
    "first_contact_date", "last_contact_date", "next_action", "next_action_date",
    "deal_value", "notes", "created_at", "updated_at",
]


def ensure_data_file():
    """Create data directory and CSV with headers if they don't exist."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not PROSPECTS_FILE.exists():
        with open(PROSPECTS_FILE, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=CSV_HEADERS)
            writer.writeheader()


def load_prospects() -> list[dict]:
    """Load all prospects from CSV."""
    ensure_data_file()
    with open(PROSPECTS_FILE, "r", newline="") as f:
        reader = csv.DictReader(f)
        return list(reader)


def save_prospects(prospects: list[dict]):
    """Save all prospects to CSV."""
    ensure_data_file()
    with open(PROSPECTS_FILE, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_HEADERS)
        writer.writeheader()
        writer.writerows(prospects)


def next_id(prospects: list[dict]) -> str:
    """Generate next prospect ID."""
    if not prospects:
        return "P-001"
    max_id = max(int(p["id"].split("-")[1]) for p in prospects)
    return f"P-{max_id + 1:03d}"


def input_with_default(prompt: str, default: str = "") -> str:
    """Get input with optional default value."""
    if default:
        result = input(f"{prompt} [{default}]: ").strip()
        return result if result else default
    return input(f"{prompt}: ").strip()


def cmd_add():
    """Add a new prospect interactively."""
    prospects = load_prospects()
    pid = next_id(prospects)
    now = datetime.now().strftime("%Y-%m-%d")

    print(f"\n{'='*60}")
    print(f"  Add New Prospect (ID: {pid})")
    print(f"{'='*60}\n")

    prospect = {
        "id": pid,
        "company": input_with_default("Company name"),
        "website": input_with_default("Website URL"),
        "size": input_with_default("Employee count (e.g., 50-100)"),
        "funding": input_with_default("Last funding (e.g., Series A, $5M)", "Unknown"),
        "support_tool": input_with_default("Support tool (zendesk/intercom/hubspot/freshdesk/helpscout/email)", "unknown"),
        "contact_name": input_with_default("Contact full name"),
        "contact_title": input_with_default("Contact title (e.g., VP Customer Success)"),
        "contact_linkedin": input_with_default("LinkedIn URL"),
        "contact_email": input_with_default("Email (if known)", ""),
        "source": input_with_default("Source (linkedin/g2/crunchbase/job_posting/producthunt/referral/community)", "linkedin"),
        "signal": input_with_default("Signal (why are they a fit? e.g., 'hiring support role')", ""),
        "channel": input_with_default(f"Outreach channel ({'/'.join(CHANNELS)})", "linkedin"),
        "status": "new",
        "first_contact_date": "",
        "last_contact_date": "",
        "next_action": "Send first outreach",
        "next_action_date": now,
        "deal_value": "",
        "notes": input_with_default("Notes (any observations)", ""),
        "created_at": now,
        "updated_at": now,
    }

    prospects.append(prospect)
    save_prospects(prospects)
    print(f"\n✅ Prospect {pid} added: {prospect['company']} ({prospect['contact_name']})")
    print(f"   Next action: {prospect['next_action']} — {prospect['next_action_date']}")


def cmd_add_quick(args: list):
    """Quick-add with minimal info: prospects.py add-quick 'Company' 'Contact' 'Title' 'linkedin_url'"""
    if len(args) < 4:
        print("Usage: prospects.py add-quick 'Company' 'Contact Name' 'Title' 'linkedin_url'")
        return

    prospects = load_prospects()
    pid = next_id(prospects)
    now = datetime.now().strftime("%Y-%m-%d")

    prospect = {
        "id": pid,
        "company": args[0],
        "website": "",
        "size": "",
        "funding": "",
        "support_tool": "",
        "contact_name": args[1],
        "contact_title": args[2],
        "contact_linkedin": args[3],
        "contact_email": "",
        "source": "linkedin",
        "signal": "",
        "channel": "linkedin",
        "status": "new",
        "first_contact_date": "",
        "last_contact_date": "",
        "next_action": "Send first outreach",
        "next_action_date": now,
        "deal_value": "",
        "notes": "",
        "created_at": now,
        "updated_at": now,
    }

    prospects.append(prospect)
    save_prospects(prospects)
    print(f"✅ {pid}: {prospect['company']} — {prospect['contact_name']} ({prospect['contact_title']})")


def cmd_list(filter_status: str = None):
    """List all prospects, optionally filtered by status."""
    prospects = load_prospects()
    if not prospects:
        print("\n  No prospects yet. Run: python3 tools/prospects.py add")
        return

    if filter_status:
        prospects = [p for p in prospects if p["status"] == filter_status]

    print(f"\n{'='*100}")
    print(f"  {'ID':<7} {'Company':<20} {'Contact':<18} {'Status':<14} {'Next Action':<25} {'Due':<12}")
    print(f"{'─'*100}")

    for p in prospects:
        status_icon = {"won": "🟢", "lost": "🔴", "not_a_fit": "⚪", "nurture": "🟡"}.get(p["status"], "🔵")
        print(f"  {p['id']:<7} {p['company'][:19]:<20} {p['contact_name'][:17]:<18} "
              f"{status_icon} {p['status']:<12} {p['next_action'][:24]:<25} {p.get('next_action_date', ''):<12}")

    print(f"{'─'*100}")
    print(f"  Total: {len(prospects)} prospects")
    if filter_status:
        print(f"  (Filtered: status = {filter_status})")
    print()


def cmd_status():
    """Show pipeline summary."""
    prospects = load_prospects()
    if not prospects:
        print("\n  No prospects yet.")
        return

    counts = {}
    for p in prospects:
        counts[p["status"]] = counts.get(p["status"], 0) + 1

    print(f"\n{'='*60}")
    print(f"  📊 Pipeline Summary")
    print(f"{'='*60}\n")

    pipeline_order = ["new", "contacted", "replied", "call_booked", "call_done",
                      "proposal_sent", "negotiating", "won", "lost", "not_a_fit", "nurture"]

    total = len(prospects)
    active = sum(counts.get(s, 0) for s in ["contacted", "replied", "call_booked", "call_done", "proposal_sent", "negotiating"])
    won = counts.get("won", 0)

    for status in pipeline_order:
        count = counts.get(status, 0)
        if count > 0:
            bar = "█" * count + "░" * (20 - min(count, 20))
            icon = {"won": "🟢", "lost": "🔴", "not_a_fit": "⚪", "nurture": "🟡"}.get(status, "🔵")
            print(f"  {icon} {status:<15} {bar} {count}")

    print(f"\n{'─'*60}")
    print(f"  Total prospects: {total}")
    print(f"  Active pipeline: {active}")
    print(f"  Won:            {won}")
    if won > 0 and total > 0:
        won_values = [p for p in prospects if p["status"] == "won" and p.get("deal_value")]
        if won_values:
            total_value = sum(float(v["deal_value"]) for v in won_values)
            print(f"  Total won value: ${total_value:,.0f}")
    print()


def cmd_follow_up():
    """Show prospects needing follow-up today or overdue."""
    prospects = load_prospects()
    today = datetime.now().strftime("%Y-%m-%d")

    due = [p for p in prospects
           if p.get("next_action_date") and p["next_action_date"] <= today
           and p["status"] not in ("won", "lost", "not_a_fit")]

    if not due:
        print("\n  ✅ No follow-ups due today. Pipeline is clean.")
        return

    print(f"\n{'='*80}")
    print(f"  ⚠️  Follow-ups Due ({len(due)} prospects)")
    print(f"{'='*80}\n")

    for p in sorted(due, key=lambda x: x.get("next_action_date", "")):
        overdue = ""
        if p["next_action_date"] < today:
            days = (datetime.strptime(today, "%Y-%m-%d") - datetime.strptime(p["next_action_date"], "%Y-%m-%d")).days
            overdue = f" [OVERDUE {days}d]"

        print(f"  {p['id']} | {p['company']} — {p['contact_name']}")
        print(f"       Action: {p['next_action']}{overdue}")
        print(f"       Status: {p['status']} | Channel: {p.get('channel', 'n/a')}")
        print()


def cmd_update(prospect_id: str):
    """Update a prospect's status and next action."""
    prospects = load_prospects()
    target = None
    for p in prospects:
        if p["id"].lower() == prospect_id.lower():
            target = p
            break

    if not target:
        print(f"\n  ❌ Prospect {prospect_id} not found.")
        return

    now = datetime.now().strftime("%Y-%m-%d")

    print(f"\n{'='*60}")
    print(f"  Update: {target['id']} — {target['company']} ({target['contact_name']})")
    print(f"  Current status: {target['status']}")
    print(f"{'='*60}\n")

    print("  Available statuses:")
    for i, s in enumerate(STATUSES, 1):
        marker = " ← current" if s == target["status"] else ""
        print(f"    {i:>2}. {s}{marker}")

    choice = input(f"\n  New status (number or name) [{target['status']}]: ").strip()
    if choice:
        if choice.isdigit() and 1 <= int(choice) <= len(STATUSES):
            target["status"] = STATUSES[int(choice) - 1]
        elif choice in STATUSES:
            target["status"] = choice

    # Update contact date
    if target["status"] in ("contacted", "replied", "call_booked", "call_done", "proposal_sent"):
        target["last_contact_date"] = now
        if not target["first_contact_date"]:
            target["first_contact_date"] = now

    # Next action
    default_actions = {
        "new": "Send first outreach",
        "contacted": "Follow up in 3 days",
        "replied": "Book discovery call",
        "call_booked": "Prepare for call",
        "call_done": "Send proposal",
        "proposal_sent": "Follow up on proposal",
        "negotiating": "Address concerns / close",
        "won": "Begin onboarding",
        "lost": "—",
        "not_a_fit": "—",
        "nurture": "Check in next month",
    }

    default_next = default_actions.get(target["status"], "Follow up")
    target["next_action"] = input_with_default("  Next action", default_next)

    # Next action date
    if target["status"] in ("won", "lost", "not_a_fit"):
        target["next_action_date"] = ""
    else:
        days_ahead = {"contacted": 3, "replied": 1, "call_booked": 0, "proposal_sent": 3, "nurture": 30}.get(target["status"], 3)
        default_date = (datetime.now() + timedelta(days=days_ahead)).strftime("%Y-%m-%d")
        target["next_action_date"] = input_with_default("  Next action date (YYYY-MM-DD)", default_date)

    # Deal value
    if target["status"] in ("proposal_sent", "negotiating", "won"):
        target["deal_value"] = input_with_default("  Deal value ($)", target.get("deal_value", ""))

    # Notes
    new_note = input_with_default("  Add note (or press Enter to skip)", "")
    if new_note:
        existing = target.get("notes", "")
        target["notes"] = f"{existing} | [{now}] {new_note}" if existing else f"[{now}] {new_note}"

    target["updated_at"] = now
    save_prospects(prospects)
    print(f"\n  ✅ Updated {target['id']} → status: {target['status']}, next: {target['next_action']} ({target['next_action_date']})")


def cmd_search(query: str):
    """Search prospects by company, contact, or notes."""
    prospects = load_prospects()
    query_lower = query.lower()

    matches = [p for p in prospects if
               query_lower in p.get("company", "").lower() or
               query_lower in p.get("contact_name", "").lower() or
               query_lower in p.get("notes", "").lower() or
               query_lower in p.get("contact_title", "").lower()]

    if not matches:
        print(f"\n  No prospects matching '{query}'.")
        return

    print(f"\n  Found {len(matches)} match(es) for '{query}':\n")
    for p in matches:
        print(f"  {p['id']} | {p['company']} — {p['contact_name']} ({p['contact_title']})")
        print(f"       Status: {p['status']} | Tool: {p.get('support_tool', 'n/a')} | Source: {p.get('source', 'n/a')}")
        if p.get("notes"):
            print(f"       Notes: {p['notes'][:80]}")
        print()


def cmd_export():
    """Export a pipeline report."""
    prospects = load_prospects()
    if not prospects:
        print("\n  No prospects to export.")
        return

    report_file = DATA_DIR / f"pipeline_report_{datetime.now().strftime('%Y%m%d')}.txt"

    with open(report_file, "w") as f:
        f.write(f"SupportNex Pipeline Report — {datetime.now().strftime('%Y-%m-%d %H:%M')}\n")
        f.write(f"{'='*70}\n\n")

        # Summary
        counts = {}
        for p in prospects:
            counts[p["status"]] = counts.get(p["status"], 0) + 1

        f.write("PIPELINE SUMMARY\n")
        f.write(f"{'-'*40}\n")
        for status in STATUSES:
            if counts.get(status, 0) > 0:
                f.write(f"  {status:<18} {counts[status]}\n")
        f.write(f"\n  Total: {len(prospects)}\n\n")

        # Active pipeline details
        active = [p for p in prospects if p["status"] not in ("won", "lost", "not_a_fit")]
        f.write(f"ACTIVE PIPELINE ({len(active)} prospects)\n")
        f.write(f"{'-'*70}\n")
        for p in active:
            f.write(f"\n  {p['id']} | {p['company']} — {p['contact_name']} ({p['contact_title']})\n")
            f.write(f"       Status: {p['status']} | Next: {p['next_action']} ({p.get('next_action_date', 'n/a')})\n")
            if p.get("notes"):
                f.write(f"       Notes: {p['notes'][:100]}\n")

        # Won deals
        won = [p for p in prospects if p["status"] == "won"]
        if won:
            f.write(f"\n\nWON DEALS ({len(won)})\n")
            f.write(f"{'-'*70}\n")
            for p in won:
                value = f"${p['deal_value']}" if p.get("deal_value") else "TBD"
                f.write(f"  {p['id']} | {p['company']} — Value: {value}\n")

    print(f"\n  ✅ Report exported: {report_file}")


def cmd_metrics():
    """Show conversion metrics."""
    prospects = load_prospects()
    if not prospects:
        print("\n  No data yet.")
        return

    total = len(prospects)
    contacted = sum(1 for p in prospects if p.get("first_contact_date"))
    replied = sum(1 for p in prospects if p["status"] in ("replied", "call_booked", "call_done", "proposal_sent", "negotiating", "won"))
    calls = sum(1 for p in prospects if p["status"] in ("call_done", "proposal_sent", "negotiating", "won"))
    proposals = sum(1 for p in prospects if p["status"] in ("proposal_sent", "negotiating", "won"))
    won = sum(1 for p in prospects if p["status"] == "won")

    print(f"\n{'='*60}")
    print(f"  📊 Conversion Metrics")
    print(f"{'='*60}\n")
    print(f"  Prospects added:    {total}")
    print(f"  Contacted:          {contacted}  ({contacted/total*100:.0f}% of total)" if total else "")
    print(f"  Replied:            {replied}  ({replied/contacted*100:.0f}% of contacted)" if contacted else f"  Replied:            {replied}")
    print(f"  Calls completed:    {calls}  ({calls/replied*100:.0f}% of replied)" if replied else f"  Calls completed:    {calls}")
    print(f"  Proposals sent:     {proposals}  ({proposals/calls*100:.0f}% of calls)" if calls else f"  Proposals sent:     {proposals}")
    print(f"  Won:                {won}  ({won/proposals*100:.0f}% of proposals)" if proposals else f"  Won:                {won}")
    print()

    if won > 0:
        won_prospects = [p for p in prospects if p["status"] == "won" and p.get("deal_value")]
        if won_prospects:
            total_value = sum(float(v["deal_value"]) for v in won_prospects)
            avg_value = total_value / len(won_prospects)
            print(f"  Total revenue won:  ${total_value:,.0f}")
            print(f"  Avg deal value:     ${avg_value:,.0f}")
            print()


def main():
    ensure_data_file()

    if len(sys.argv) < 2:
        print(__doc__)
        return

    command = sys.argv[1].lower()

    if command == "add":
        if len(sys.argv) > 2 and sys.argv[2] != "--help":
            # Quick add mode
            cmd_add_quick(sys.argv[2:])
        else:
            cmd_add()
    elif command == "add-quick":
        cmd_add_quick(sys.argv[2:])
    elif command == "list":
        filter_status = sys.argv[2] if len(sys.argv) > 2 else None
        cmd_list(filter_status)
    elif command == "status":
        cmd_status()
    elif command == "follow-up" or command == "followup":
        cmd_follow_up()
    elif command == "update":
        if len(sys.argv) < 3:
            print("Usage: prospects.py update <prospect-id>")
            return
        cmd_update(sys.argv[2])
    elif command == "search":
        if len(sys.argv) < 3:
            print("Usage: prospects.py search <query>")
            return
        cmd_search(" ".join(sys.argv[2:]))
    elif command == "export":
        cmd_export()
    elif command == "metrics":
        cmd_metrics()
    else:
        print(f"Unknown command: {command}")
        print(__doc__)


if __name__ == "__main__":
    main()
