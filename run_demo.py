#!/usr/bin/env python3
"""
SupportNex Demo Runner (No API Key Required)
=============================================
This runs the full demo using the mock agent — perfect for:
- Recording Loom videos
- Testing the pipeline logic
- Showing prospects how the system works
- Verifying the architecture

For production (with real LLM responses): set OPENAI_API_KEY in .env and use demo.py
"""

import sys
import json
from pathlib import Path
from datetime import datetime

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import box

from mock_agent import MockSupportAgent, Action

console = Console(width=100)


DEMO_TICKETS = [
    {
        "id": "T-001",
        "from": "sarah@techcorp.com",
        "subject": "Can't access my account after password change",
        "body": "Hi, I changed my password yesterday but now I can't log in. It keeps saying invalid credentials. I've tried both my old and new password. Please help, I have a deadline today.",
    },
    {
        "id": "T-002",
        "from": "accounting@growthio.com",
        "subject": "Need July invoice with VAT number",
        "body": "Hello, I need the invoice for July for our accounting team. Where can I download it? Also, can you add our company VAT number to it? VAT: DE123456789",
    },
    {
        "id": "T-003",
        "from": "mike@startupxyz.com",
        "subject": "How do I upgrade to Professional?",
        "body": "We're growing and need more features. How do I upgrade from Starter to Professional? Will we lose any data? Is it prorated?",
    },
    {
        "id": "T-004",
        "from": "devops@saasplatform.io",
        "subject": "Slack integration not sending notifications",
        "body": "I connected Slack last week but I'm not getting any notifications in our #projects channel. I've checked the settings and everything looks enabled. What am I missing?",
    },
    {
        "id": "T-005",
        "from": "angry_customer@bigcorp.com",
        "subject": "I WANT A FULL REFUND NOW",
        "body": "This product is not what was advertised. The dashboard is impossibly slow, features don't work as described, and your support has been unhelpful. I want a complete refund for the last 3 months. If I don't hear back today I'm disputing the charges with my bank.",
    },
    {
        "id": "T-006",
        "from": "jess@midmarket.co",
        "subject": "How to export all our data?",
        "body": "Can you explain how to export all our project data? We need it in CSV format for a quarterly report. Thanks!",
    },
    {
        "id": "T-007",
        "from": "cto@enterprise.com",
        "subject": "API rate limits for Professional plan",
        "body": "What are the exact API rate limits on the Professional plan? We're building an integration and need to know the constraints before we architect our solution.",
    },
]


def display_result(ticket: dict, result):
    """Display a ticket processing result with rich formatting."""

    console.print()

    # Incoming ticket
    header = f"From: {ticket['from']}\nSubject: {ticket['subject']}"
    console.print(Panel(
        f"[dim]{header}[/dim]\n\n{ticket['body']}",
        title=f"📩 Ticket [{ticket['id']}]",
        border_style="blue",
        padding=(1, 2),
    ))

    # Classification
    sentiment_colors = {"positive": "green", "neutral": "white", "negative": "yellow", "angry": "red"}
    urgency_colors = {"low": "green", "medium": "yellow", "high": "red"}
    
    classification = result.classification
    s_color = sentiment_colors.get(classification.sentiment, "white")
    u_color = urgency_colors.get(classification.urgency, "white")

    class_table = Table(box=box.SIMPLE, show_header=False, padding=(0, 2))
    class_table.add_column("Key", style="dim", width=12)
    class_table.add_column("Value")
    class_table.add_row("Category", f"[bold]{classification.category}[/bold]")
    class_table.add_row("Urgency", f"[{u_color}]{classification.urgency}[/{u_color}]")
    class_table.add_row("Sentiment", f"[{s_color}]{classification.sentiment}[/{s_color}]")
    class_table.add_row("Restricted", f"{'🚫 YES — ESCALATE' if classification.is_restricted else '✓ No'}")

    console.print(Panel(class_table, title="🔍 Step 1: Classification", border_style="cyan"))

    # Knowledge retrieval
    if result.knowledge_sources:
        kb_lines = []
        for src in result.knowledge_sources:
            bar = "█" * int(src["relevance"] * 10) + "░" * (10 - int(src["relevance"] * 10))
            kb_lines.append(f"  [{bar}] {src['relevance']:.0%}  {src['title']}")
        console.print(Panel("\n".join(kb_lines), title="📚 Step 2: Knowledge Retrieved", border_style="magenta"))

    # Decision
    action_display = {
        Action.AUTO_RESOLVE: ("✅ AUTO-RESOLVE", "green", "Sending response to customer automatically"),
        Action.DRAFT_FOR_REVIEW: ("📝 DRAFT FOR REVIEW", "yellow", "Response queued for human approval"),
        Action.ESCALATE: ("🚨 ESCALATE TO HUMAN", "red", "Routing to support team immediately"),
    }

    label, color, desc = action_display[result.action]
    conf_bar = "█" * int(result.confidence_score * 20) + "░" * (20 - int(result.confidence_score * 20))

    decision_text = (
        f"[bold {color}]{label}[/bold {color}]\n\n"
        f"Confidence: [{color}]{conf_bar}[/{color}] {result.confidence_score:.0%}\n"
        f"Reasoning: {result.confidence_reasoning}\n\n"
        f"[dim]{desc}[/dim]"
    )
    console.print(Panel(decision_text, title="⚡ Step 3: Decision", border_style=color))

    # Response or escalation
    if result.action in (Action.AUTO_RESOLVE, Action.DRAFT_FOR_REVIEW) and result.response_text:
        title = "💬 Response (Sent to Customer)" if result.action == Action.AUTO_RESOLVE else "💬 Response (Draft — Awaiting Approval)"
        border = "green" if result.action == Action.AUTO_RESOLVE else "yellow"
        console.print(Panel(result.response_text, title=title, border_style=border, padding=(1, 2)))
    elif result.escalation_note:
        console.print(Panel(
            f"[bold]Reason:[/bold] {result.escalation_reason}\n\n"
            f"[bold]Internal Note:[/bold]\n{result.escalation_note}",
            title="🚨 Escalation Details (Internal — Not Sent to Customer)",
            border_style="red", padding=(1, 2),
        ))

    console.print(f"  [dim]⏱ Processed in {result.processing_time_ms}ms[/dim]")
    console.print("─" * 100)


def run_demo():
    """Run the full demonstration."""

    console.print()
    console.print(Panel(
        "[bold white on blue] SupportNex AI Support Agent — Live Demo [/bold white on blue]\n\n"
        "Processing 7 incoming support tickets through the full pipeline:\n\n"
        "  [cyan]Step 1:[/cyan] Classification (category, urgency, sentiment, safety)\n"
        "  [magenta]Step 2:[/magenta] Knowledge Retrieval (search company documentation)\n"
        "  [green]Step 3:[/green] Decision Engine (resolve / draft / escalate)\n\n"
        "[dim]Thresholds:\n"
        "  ≥ 85% confidence → Auto-resolve (send response)\n"
        "  60–84% confidence → Draft for review (human approves)\n"
        "  < 60% confidence → Escalate to human\n"
        "  Restricted actions → ALWAYS escalate[/dim]",
        border_style="bold blue",
        padding=(1, 2),
    ))

    console.print("\n[dim]Initializing agent...[/dim]")
    agent = MockSupportAgent()
    console.print("[green]✓ Agent ready. Knowledge base loaded (12 articles).[/green]\n")

    # Process tickets
    results = []
    for ticket in DEMO_TICKETS:
        result = agent.process_ticket(ticket["body"])
        results.append(result)
        display_result(ticket, result)

    # Summary
    console.print()
    summary = Table(title="📊 Session Summary", box=box.ROUNDED, show_lines=True)
    summary.add_column("Ticket", style="bold", width=8)
    summary.add_column("From", width=25)
    summary.add_column("Category", width=14)
    summary.add_column("Confidence", width=12)
    summary.add_column("Action", width=20)
    summary.add_column("Time", width=8)

    action_styles = {
        Action.AUTO_RESOLVE: "[green]✅ Resolved[/green]",
        Action.DRAFT_FOR_REVIEW: "[yellow]📝 Drafted[/yellow]",
        Action.ESCALATE: "[red]🚨 Escalated[/red]",
    }

    for ticket, result in zip(DEMO_TICKETS, results):
        summary.add_row(
            ticket["id"],
            ticket["from"],
            result.classification.category,
            f"{result.confidence_score:.0%}",
            action_styles[result.action],
            f"{result.processing_time_ms}ms",
        )
    console.print(summary)

    # Performance stats
    auto = sum(1 for r in results if r.action == Action.AUTO_RESOLVE)
    draft = sum(1 for r in results if r.action == Action.DRAFT_FOR_REVIEW)
    esc = sum(1 for r in results if r.action == Action.ESCALATE)
    total = len(results)
    avg_time = sum(r.processing_time_ms for r in results) / total

    console.print(Panel(
        f"[green]✅ Auto-resolved:[/green]  {auto}/{total} ({auto/total:.0%})\n"
        f"[yellow]📝 Drafted:[/yellow]        {draft}/{total} ({draft/total:.0%})\n"
        f"[red]🚨 Escalated:[/red]      {esc}/{total} ({esc/total:.0%})\n"
        f"\n"
        f"[bold]Overall automation rate:[/bold] {(auto + draft)/total:.0%} "
        f"(tickets handled or prepared by AI)\n"
        f"[bold]Human-only required:[/bold]    {esc/total:.0%} of tickets\n"
        f"[bold]Avg processing time:[/bold]    {avg_time:.0f}ms per ticket\n"
        f"\n"
        f"[dim]In production with 300 tickets/week at 60% automation:\n"
        f"→ 180 tickets handled by AI\n"
        f"→ ~30 hours/week of support time saved\n"
        f"→ ~$4,500/month in equivalent labor value[/dim]",
        title="📈 Performance Metrics",
        border_style="bold green",
        padding=(1, 2),
    ))

    # Save log
    log_dir = Path(__file__).parent / "logs"
    log_dir.mkdir(exist_ok=True)
    log_file = log_dir / f"demo_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    log_data = {
        "timestamp": datetime.now().isoformat(),
        "tickets_processed": total,
        "auto_resolved": auto,
        "drafted": draft,
        "escalated": esc,
        "automation_rate": f"{(auto+draft)/total:.0%}",
        "results": [r.to_dict() for r in results],
    }
    with open(log_file, "w") as f:
        json.dump(log_data, f, indent=2, default=str)

    console.print(f"\n[dim]Results logged: {log_file}[/dim]")
    console.print(f"[bold green]\n✓ Demo complete.[/bold green]\n")


if __name__ == "__main__":
    run_demo()
