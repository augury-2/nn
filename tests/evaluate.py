"""
SupportNex Evaluation Runner
Tests the agent against predefined test cases and reports accuracy.
Use this to validate agent performance before client demos.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv(Path(__file__).parent.parent / ".env")

from rich.console import Console
from rich.table import Table
from rich import box

from agent import SupportAgent, Action

console = Console(width=120)


def run_evaluation():
    """Run all test cases and report results."""
    # Load test cases
    test_path = Path(__file__).parent / "test_cases.json"
    with open(test_path) as f:
        test_cases = json.load(f)

    console.print(f"\n[bold]Running {len(test_cases)} test cases...[/bold]\n")

    agent = SupportAgent()

    results = []
    for tc in test_cases:
        result = agent.process_ticket(tc["ticket"])

        # Evaluate
        category_match = result.classification.category == tc["expected_category"]
        action_match = result.action.value == tc["expected_action"]

        # For escalation cases, we don't care about confidence minimum
        if tc["expected_action"] == "escalate":
            confidence_ok = True  # Escalation happened regardless of score
        else:
            confidence_ok = result.confidence_score >= tc["expected_min_confidence"]

        passed = category_match and action_match

        results.append({
            "test_id": tc["id"],
            "ticket_preview": tc["ticket"][:60] + "..." if len(tc["ticket"]) > 60 else tc["ticket"],
            "expected_category": tc["expected_category"],
            "actual_category": result.classification.category,
            "category_match": category_match,
            "expected_action": tc["expected_action"],
            "actual_action": result.action.value,
            "action_match": action_match,
            "confidence": result.confidence_score,
            "expected_min_confidence": tc["expected_min_confidence"],
            "confidence_ok": confidence_ok,
            "passed": passed,
            "time_ms": result.processing_time_ms,
        })

    # Display results table
    table = Table(title="Evaluation Results", box=box.ROUNDED, show_lines=True)
    table.add_column("ID", width=8)
    table.add_column("Ticket", width=40)
    table.add_column("Cat", width=6)
    table.add_column("Action", width=6)
    table.add_column("Conf", width=6)
    table.add_column("Status", width=8)
    table.add_column("Time", width=6)

    for r in results:
        cat_icon = "✓" if r["category_match"] else "✗"
        act_icon = "✓" if r["action_match"] else "✗"
        conf_icon = "✓" if r["confidence_ok"] else "✗"
        status = "[green]PASS[/green]" if r["passed"] else "[red]FAIL[/red]"

        table.add_row(
            r["test_id"],
            r["ticket_preview"],
            f"{'[green]' if r['category_match'] else '[red]'}{cat_icon}[/]",
            f"{'[green]' if r['action_match'] else '[red]'}{act_icon}[/]",
            f"{'[green]' if r['confidence_ok'] else '[yellow]'}{r['confidence']:.0%}[/]",
            status,
            f"{r['time_ms']}ms",
        )

    console.print(table)

    # Summary
    total = len(results)
    passed = sum(1 for r in results if r["passed"])
    cat_correct = sum(1 for r in results if r["category_match"])
    action_correct = sum(1 for r in results if r["action_match"])

    console.print(f"\n[bold]Summary:[/bold]")
    console.print(f"  Overall pass rate: {passed}/{total} ({passed/total:.0%})")
    console.print(f"  Category accuracy: {cat_correct}/{total} ({cat_correct/total:.0%})")
    console.print(f"  Action accuracy:   {action_correct}/{total} ({action_correct/total:.0%})")
    console.print(f"  Avg processing time: {sum(r['time_ms'] for r in results)/total:.0f}ms")

    # Show failures
    failures = [r for r in results if not r["passed"]]
    if failures:
        console.print(f"\n[bold red]Failures ({len(failures)}):[/bold red]")
        for f in failures:
            console.print(f"  {f['test_id']}: Expected {f['expected_category']}/{f['expected_action']}, "
                         f"got {f['actual_category']}/{f['actual_action']} (conf: {f['confidence']:.0%})")

    return passed / total


if __name__ == "__main__":
    accuracy = run_evaluation()
    sys.exit(0 if accuracy >= 0.80 else 1)
