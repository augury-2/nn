"""
SupportNex Demo Runner
Processes sample tickets and displays results beautifully.
This is what you run on screen for the Loom recording.
"""

import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
load_dotenv()

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich import box

from agent import SupportAgent, Action

console = Console(width=100)


# --- SAMPLE TICKETS ---
DEMO_TICKETS = [
    {
        "id": "T-001",
        "subject": "Can't access my account after password change",
        "body": "Hi, I changed my password yesterday but now I can't log in. It keeps saying invalid credentials. I've tried both my old and new password. Please help, I have a deadline today.",
    },
    {
        "id": "T-002",
        "subject": "Where is my invoice?",
        "body": "Hello, I need the invoice for July for our accounting team. Where can I download it? Also, can you add our company VAT number to it? VAT: DE123456789",
    },
    {
        "id": "T-003",
        "subject": "How do I upgrade to Professional?",
        "body": "We're growing and need more features. How do I upgrade from Starter to Professional? Will we lose any data? Is it prorated?",
    },
    {
        "id": "T-004",
        "subject": "Slack integration not sending notifications",
        "body": "I connected Slack last week but I'm not getting any notifications in our #projects channel. I've checked the settings and everything looks enabled. What am I missing?",
    },
    {
        "id": "T-005",
        "subject": "I want a full refund",
        "body": "This product is not what was advertised. The dashboard is impossibly slow, features don't work as described, and your support has been unhelpful. I want a complete refund for the last 3 months. If I don't hear back today I'm disputing the charges with my bank.",
    },
]


def display_result(ticket: dict, result):
    """Display a single ticket processing result."""

    # Ticket panel
    console.print()
    console.print(Panel(
        f"[bold]{ticket['subject']}[/bold]\n\n{ticket['body']}",
        title=f"📩 Incoming Ticket [{ticket['id']}]",
        border_style="blue",
        padding=(1, 2),
    ))

    # Classification
    sentiment_colors = {
        "positive": "green",
        "neutral": "white",
        "negative": "yellow",
        "angry": "red",
    }
    urgency_colors = {
        "low": "green",
        "medium": "yellow",
        "high": "red",
    }

    classification = result.classification
    sent_color = sentiment_colors.get(classification.sentiment, "white")
    urg_color = urgency_colors.get(classification.urgency, "white")

    class_table = Table(box=box.SIMPLE, show_header=False, padding=(0, 2))
    class_table.add_column("Key", style="dim")
    class_table.add_column("Value")
    class_table.add_row("Category", f"[bold]{classification.category}[/bold]")
    class_table.add_row("Urgency", f"[{urg_color}]{classification.urgency}[/{urg_color}]")
    class_table.add_row("Sentiment", f"[{sent_color}]{classification.sentiment}[/{sent_color}]")
    class_table.add_row("Restricted", f"{'🚫 YES' if classification.is_restricted else '✓ No'}")
    class_table.add_row("Reasoning", classification.reasoning)

    console.print(Panel(class_table, title="🔍 Classification", border_style="cyan"))

    # Knowledge sources
    if result.knowledge_sources:
        kb_text = ""
        for src in result.knowledge_sources:
            relevance_bar = "█" * int(src["relevance"] * 10) + "░" * (10 - int(src["relevance"] * 10))
            kb_text += f"  [{relevance_bar}] {src['relevance']:.0%}  {src['title']}\n"
        console.print(Panel(kb_text.strip(), title="📚 Knowledge Retrieved", border_style="magenta"))

    # Decision
    action_display = {
        Action.AUTO_RESOLVE: ("✅ AUTO-RESOLVE", "green", "Response sent to customer automatically"),
        Action.DRAFT_FOR_REVIEW: ("📝 DRAFT FOR REVIEW", "yellow", "Response drafted — awaiting human approval"),
        Action.ESCALATE: ("🚨 ESCALATE TO HUMAN", "red", "Routed to support team immediately"),
    }

    action_label, action_color, action_desc = action_display[result.action]
    confidence_bar = "█" * int(result.confidence_score * 20) + "░" * (20 - int(result.confidence_score * 20))

    decision_text = (
        f"[bold {action_color}]{action_label}[/bold {action_color}]\n\n"
        f"Confidence: [{action_color}]{confidence_bar}[/{action_color}] {result.confidence_score:.0%}\n"
        f"Reasoning: {result.confidence_reasoning}\n\n"
        f"[dim]{action_desc}[/dim]"
    )
    console.print(Panel(decision_text, title="⚡ Decision", border_style=action_color))

    # Response or escalation note
    if result.action in (Action.AUTO_RESOLVE, Action.DRAFT_FOR_REVIEW):
        response_title = "💬 Response (Sent)" if result.action == Action.AUTO_RESOLVE else "💬 Response (Draft — Needs Approval)"
        console.print(Panel(
            result.response_text or "[No response generated]",
            title=response_title,
            border_style="green" if result.action == Action.AUTO_RESOLVE else "yellow",
            padding=(1, 2),
        ))
    elif result.escalation_note:
        console.print(Panel(
            f"[bold]Reason:[/bold] {result.escalation_reason}\n\n"
            f"[bold]Internal Note for Agent:[/bold]\n{result.escalation_note}",
            title="🚨 Escalation Details",
            border_style="red",
            padding=(1, 2),
        ))

    # Processing time
    console.print(f"  [dim]Processed in {result.processing_time_ms}ms[/dim]")
    console.print("─" * 100)


def run_demo():
    """Run the full demo with all sample tickets."""

    console.print()
    console.print(Panel(
        "[bold white]SupportNex AI Support Agent Demo[/bold white]\n\n"
        "Processing 5 sample tickets through the full pipeline:\n"
        "Classification → Safety Check → Knowledge Retrieval → Response → Decision\n\n"
        f"[dim]Auto-resolve threshold: ≥85% confidence\n"
        f"Draft-for-review threshold: 60–84% confidence\n"
        f"Escalate threshold: <60% confidence or restricted action[/dim]",
        title="🤖 SupportNex",
        border_style="bold blue",
        padding=(1, 2),
    ))

    # Initialize agent
    console.print("\n[dim]Initializing agent and loading knowledge base...[/dim]")
    agent = SupportAgent()
    console.print("[green]✓ Agent ready[/green]\n")

    # Process each ticket
    results = []
    for ticket in DEMO_TICKETS:
        result = agent.process_ticket(ticket["body"])
        results.append(result)
        display_result(ticket, result)

    # Summary table
    console.print()
    summary = Table(title="📊 Summary", box=box.ROUNDED, show_lines=True)
    summary.add_column("Ticket", style="bold")
    summary.add_column("Category")
    summary.add_column("Confidence")
    summary.add_column("Action")
    summary.add_column("Time")

    action_styles = {
        Action.AUTO_RESOLVE: "[green]✅ Auto-resolved[/green]",
        Action.DRAFT_FOR_REVIEW: "[yellow]📝 Drafted[/yellow]",
        Action.ESCALATE: "[red]🚨 Escalated[/red]",
    }

    for ticket, result in zip(DEMO_TICKETS, results):
        summary.add_row(
            ticket["id"],
            result.classification.category,
            f"{result.confidence_score:.0%}",
            action_styles[result.action],
            f"{result.processing_time_ms}ms",
        )

    console.print(summary)

    # Stats
    auto_resolved = sum(1 for r in results if r.action == Action.AUTO_RESOLVE)
    drafted = sum(1 for r in results if r.action == Action.DRAFT_FOR_REVIEW)
    escalated = sum(1 for r in results if r.action == Action.ESCALATE)
    total = len(results)
    avg_time = sum(r.processing_time_ms for r in results) / total

    console.print(Panel(
        f"[green]Auto-resolved:[/green] {auto_resolved}/{total} ({auto_resolved/total:.0%})\n"
        f"[yellow]Drafted for review:[/yellow] {drafted}/{total} ({drafted/total:.0%})\n"
        f"[red]Escalated:[/red] {escalated}/{total} ({escalated/total:.0%})\n"
        f"\n"
        f"[bold]Automation rate:[/bold] {(auto_resolved + drafted)/total:.0%} "
        f"(tickets handled or prepared by AI)\n"
        f"[bold]Average processing time:[/bold] {avg_time:.0f}ms per ticket\n"
        f"\n"
        f"[dim]In production, this translates to approximately "
        f"{auto_resolved + drafted} out of every {total} tickets requiring zero or minimal "
        f"human effort — saving an estimated 5-10 minutes per auto-resolved ticket.[/dim]",
        title="📈 Performance Metrics",
        border_style="bold green",
        padding=(1, 2),
    ))

    # Save results to log
    log_path = Path(__file__).parent / "logs" / f"demo_run_{int(results[0].timestamp.replace(':', '').replace('-', '').split('.')[0].replace('T', ''))}.json"
    log_data = {
        "run_timestamp": results[0].timestamp,
        "tickets_processed": total,
        "auto_resolved": auto_resolved,
        "drafted": drafted,
        "escalated": escalated,
        "results": [r.to_dict() for r in results],
    }
    with open(log_path, "w") as f:
        json.dump(log_data, f, indent=2, default=str)

    console.print(f"\n[dim]Full results logged to: {log_path}[/dim]\n")


def run_interactive():
    """Interactive mode — type a ticket and see the result."""
    console.print(Panel(
        "[bold]Interactive Mode[/bold]\n\n"
        "Type a support ticket message and see how the AI agent handles it.\n"
        "Type 'quit' to exit.",
        title="🤖 SupportNex Interactive",
        border_style="blue",
    ))

    agent = SupportAgent()

    while True:
        console.print()
        ticket_text = console.input("[bold blue]Enter ticket message:[/bold blue] ")
        if ticket_text.lower() in ("quit", "exit", "q"):
            break

        result = agent.process_ticket(ticket_text)
        display_result(
            {"id": "LIVE", "subject": "Live ticket", "body": ticket_text},
            result,
        )


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--interactive":
        run_interactive()
    else:
        run_demo()
