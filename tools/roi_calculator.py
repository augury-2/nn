#!/usr/bin/env python3
"""
SupportNex ROI Calculator
===========================
Calculates client-specific ROI based on discovery call data.
Outputs a professional analysis you can include in proposals or share on calls.

Usage:
    python3 tools/roi_calculator.py              - Interactive mode
    python3 tools/roi_calculator.py --example    - Run with example data
"""

import sys
import json
from datetime import datetime
from pathlib import Path


def calculate_roi(
    company_name: str,
    tickets_per_week: int,
    pct_repetitive: float,
    avg_minutes_per_ticket: float,
    support_team_size: int,
    avg_agent_salary_monthly: float,
    setup_fee: float,
    monthly_fee: float,
    currency: str = "USD",
) -> dict:
    """
    Calculate comprehensive ROI analysis.
    
    Returns dict with all metrics needed for proposals.
    """
    # --- Core calculations ---
    repetitive_per_week = tickets_per_week * (pct_repetitive / 100)
    repetitive_per_month = repetitive_per_week * 4.33
    total_per_month = tickets_per_week * 4.33

    # Labor hours consumed by repetitive tickets
    hours_repetitive_per_month = repetitive_per_month * (avg_minutes_per_ticket / 60)

    # Fully loaded cost (salary × 1.3 for benefits/overhead / 160 working hours)
    fully_loaded_hourly = (avg_agent_salary_monthly * 1.3) / 160

    # Monthly cost of repetitive work
    monthly_cost_repetitive = hours_repetitive_per_month * fully_loaded_hourly

    # --- Automation scenarios ---
    scenarios = {
        "conservative": {"rate": 0.40, "label": "Conservative (40%)"},
        "base": {"rate": 0.50, "label": "Base (50%)"},
        "optimistic": {"rate": 0.60, "label": "Optimistic (60%)"},
    }

    for key, scenario in scenarios.items():
        rate = scenario["rate"]
        tickets_automated = repetitive_per_month * rate
        hours_saved = hours_repetitive_per_month * rate
        labor_savings = monthly_cost_repetitive * rate
        net_monthly = labor_savings - monthly_fee
        net_annual = (net_monthly * 12) - setup_fee
        roi_pct = (net_annual / (setup_fee + monthly_fee * 12)) * 100 if (setup_fee + monthly_fee * 12) > 0 else 0
        equivalent_fte = hours_saved / 160
        cost_per_resolution_ai = monthly_fee / tickets_automated if tickets_automated > 0 else 0
        cost_per_resolution_human = fully_loaded_hourly * (avg_minutes_per_ticket / 60)

        scenario.update({
            "tickets_automated_per_month": round(tickets_automated),
            "hours_saved_per_month": round(hours_saved, 1),
            "hours_saved_per_week": round(hours_saved / 4.33, 1),
            "labor_savings_monthly": round(labor_savings, 2),
            "net_monthly_value": round(net_monthly, 2),
            "net_annual_value": round(net_annual, 2),
            "roi_percentage": round(roi_pct, 1),
            "equivalent_fte": round(equivalent_fte, 2),
            "cost_per_resolution_ai": round(cost_per_resolution_ai, 2),
            "cost_per_resolution_human": round(cost_per_resolution_human, 2),
            "payback_months": round(setup_fee / net_monthly, 1) if net_monthly > 0 else float('inf'),
        })

    # --- Summary metrics ---
    base = scenarios["base"]
    
    # Cost comparison: hiring vs SupportNex
    annual_supportnex_cost = setup_fee + (monthly_fee * 12)
    annual_hire_cost = avg_agent_salary_monthly * 12 * 1.3  # one full agent, loaded

    return {
        "company": company_name,
        "inputs": {
            "tickets_per_week": tickets_per_week,
            "pct_repetitive": pct_repetitive,
            "avg_minutes_per_ticket": avg_minutes_per_ticket,
            "support_team_size": support_team_size,
            "avg_agent_salary_monthly": avg_agent_salary_monthly,
            "setup_fee": setup_fee,
            "monthly_fee": monthly_fee,
        },
        "derived": {
            "repetitive_per_week": round(repetitive_per_week),
            "repetitive_per_month": round(repetitive_per_month),
            "total_per_month": round(total_per_month),
            "hours_on_repetitive_monthly": round(hours_repetitive_per_month, 1),
            "fully_loaded_hourly": round(fully_loaded_hourly, 2),
            "monthly_cost_repetitive": round(monthly_cost_repetitive, 2),
            "annual_cost_repetitive": round(monthly_cost_repetitive * 12, 2),
        },
        "scenarios": scenarios,
        "comparison": {
            "annual_supportnex_cost": round(annual_supportnex_cost, 2),
            "annual_hire_cost": round(annual_hire_cost, 2),
            "savings_vs_hire": round(annual_hire_cost - annual_supportnex_cost, 2),
            "pct_savings_vs_hire": round((1 - annual_supportnex_cost / annual_hire_cost) * 100, 1) if annual_hire_cost > 0 else 0,
        },
        "calculated_at": datetime.now().isoformat(),
    }


def format_currency(amount: float, currency: str = "USD") -> str:
    """Format a number as currency."""
    if currency == "USD":
        return f"${amount:,.0f}"
    elif currency == "INR":
        return f"₹{amount:,.0f}"
    return f"{amount:,.0f} {currency}"


def print_report(result: dict, currency: str = "USD"):
    """Print a formatted ROI report to terminal."""
    c = result
    fmt = lambda x: format_currency(x, currency)

    print()
    print("=" * 70)
    print(f"  📊 ROI ANALYSIS: {c['company']}")
    print(f"  Generated: {datetime.now().strftime('%B %d, %Y')}")
    print("=" * 70)

    # Input summary
    print(f"\n  INPUT DATA")
    print(f"  {'─' * 50}")
    inp = c["inputs"]
    print(f"  Tickets/week:           {inp['tickets_per_week']}")
    print(f"  Repetitive %:           {inp['pct_repetitive']}%")
    print(f"  Avg time/ticket:        {inp['avg_minutes_per_ticket']} minutes")
    print(f"  Support team:           {inp['support_team_size']} agents")
    print(f"  Avg agent salary:       {fmt(inp['avg_agent_salary_monthly'])}/month")
    print(f"  SupportNex setup:       {fmt(inp['setup_fee'])}")
    print(f"  SupportNex monthly:     {fmt(inp['monthly_fee'])}/month")

    # Derived metrics
    print(f"\n  CURRENT COST OF REPETITIVE WORK")
    print(f"  {'─' * 50}")
    d = c["derived"]
    print(f"  Repetitive tickets/month:   {d['repetitive_per_month']}")
    print(f"  Hours on repetitive/month:  {d['hours_on_repetitive_monthly']} hrs")
    print(f"  Fully loaded hourly rate:   {fmt(d['fully_loaded_hourly'])}/hr")
    print(f"  Monthly cost (repetitive):  {fmt(d['monthly_cost_repetitive'])}")
    print(f"  Annual cost (repetitive):   {fmt(d['annual_cost_repetitive'])}")

    # Scenarios
    print(f"\n  AUTOMATION SCENARIOS")
    print(f"  {'─' * 50}")
    print(f"  {'Metric':<28} {'Conservative':<16} {'Base':<16} {'Optimistic':<16}")
    print(f"  {'─' * 76}")

    sc = c["scenarios"]
    rows = [
        ("Automation rate", lambda s: f"{int(s['rate']*100)}%"),
        ("Tickets resolved/mo", lambda s: f"{s['tickets_automated_per_month']}"),
        ("Hours saved/month", lambda s: f"{s['hours_saved_per_month']} hrs"),
        ("Hours saved/week", lambda s: f"{s['hours_saved_per_week']} hrs"),
        ("Labor savings/month", lambda s: fmt(s['labor_savings_monthly'])),
        ("Net value/month", lambda s: fmt(s['net_monthly_value'])),
        ("Net value/year", lambda s: fmt(s['net_annual_value'])),
        ("ROI %", lambda s: f"{s['roi_percentage']}%"),
        ("Payback period", lambda s: f"{s['payback_months']:.1f} months" if s['payback_months'] < 100 else "N/A"),
        ("Equivalent FTE", lambda s: f"{s['equivalent_fte']}"),
        ("Cost/resolution (AI)", lambda s: fmt(s['cost_per_resolution_ai'])),
        ("Cost/resolution (human)", lambda s: fmt(s['cost_per_resolution_human'])),
    ]

    for label, fn in rows:
        print(f"  {label:<28} {fn(sc['conservative']):<16} {fn(sc['base']):<16} {fn(sc['optimistic']):<16}")

    # Hire comparison
    print(f"\n  COMPARISON: SUPPORTNEX vs. HIRING")
    print(f"  {'─' * 50}")
    comp = c["comparison"]
    print(f"  Annual SupportNex cost:     {fmt(comp['annual_supportnex_cost'])}")
    print(f"  Annual cost of 1 hire:      {fmt(comp['annual_hire_cost'])}")
    print(f"  Savings vs. hiring:         {fmt(comp['savings_vs_hire'])} ({comp['pct_savings_vs_hire']}% less)")

    # Bottom line
    print(f"\n  {'═' * 50}")
    print(f"  💰 BOTTOM LINE (Base scenario)")
    print(f"  {'═' * 50}")
    base = sc["base"]
    print(f"\n  The AI agent handles ~{base['tickets_automated_per_month']} tickets/month automatically,")
    print(f"  freeing {base['hours_saved_per_week']} hours/week of your team's time.")
    print()
    if base["net_monthly_value"] > 0:
        print(f"  Net monthly value:  {fmt(base['net_monthly_value'])}/month")
        print(f"  Net annual value:   {fmt(base['net_annual_value'])}/year")
        print(f"  ROI:                {base['roi_percentage']}%")
        print(f"  Payback:            {base['payback_months']:.1f} months")
    else:
        print(f"  The labor savings ({fmt(base['labor_savings_monthly'])}/mo) roughly offset the")
        print(f"  management fee ({fmt(c['inputs']['monthly_fee'])}/mo).")
        print(f"  The real value: team capacity, speed, and deferred hiring.")
    print()
    print(f"  Compared to hiring: SupportNex costs {comp['pct_savings_vs_hire']}% less than")
    print(f"  one additional support agent and goes live in 14 days (not 60+ days to hire).")
    print()
    print("=" * 70)


def interactive_mode():
    """Run the calculator interactively."""
    print("\n" + "=" * 60)
    print("  SupportNex ROI Calculator")
    print("  Enter client data from discovery call")
    print("=" * 60 + "\n")

    def get_float(prompt, default=None):
        while True:
            d = f" [{default}]" if default else ""
            val = input(f"  {prompt}{d}: ").strip()
            if not val and default is not None:
                return float(default)
            try:
                return float(val)
            except ValueError:
                print("    → Please enter a number.")

    def get_int(prompt, default=None):
        return int(get_float(prompt, default))

    company = input("  Company name: ").strip() or "Client"
    tickets = get_int("Tickets per week", 300)
    pct_rep = get_float("Estimated % repetitive (e.g., 50)", 50)
    avg_min = get_float("Avg minutes per ticket (e.g., 7)", 7)
    team_size = get_int("Support team size", 4)
    salary = get_float("Avg agent monthly salary USD (e.g., 5000)", 5000)

    print("\n  SupportNex pricing for this client:")
    setup = get_float("Setup fee USD (2500-5000)", 3500)
    monthly = get_float("Monthly fee USD (750-2000)", 1500)

    result = calculate_roi(
        company_name=company,
        tickets_per_week=tickets,
        pct_repetitive=pct_rep,
        avg_minutes_per_ticket=avg_min,
        support_team_size=team_size,
        avg_agent_salary_monthly=salary,
        setup_fee=setup,
        monthly_fee=monthly,
    )

    print_report(result)

    # Save to file
    data_dir = Path(__file__).parent.parent / "data"
    data_dir.mkdir(exist_ok=True)
    filename = f"roi_{company.lower().replace(' ', '_')}_{datetime.now().strftime('%Y%m%d')}.json"
    filepath = data_dir / filename
    with open(filepath, "w") as f:
        json.dump(result, f, indent=2)
    print(f"  📁 Saved: {filepath}\n")

    return result


def example_mode():
    """Run with example data to show the output format."""
    result = calculate_roi(
        company_name="TaskFlow (Example)",
        tickets_per_week=350,
        pct_repetitive=50,
        avg_minutes_per_ticket=7,
        support_team_size=5,
        avg_agent_salary_monthly=5000,
        setup_fee=4000,
        monthly_fee=1500,
    )
    print_report(result)
    return result


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--example":
        example_mode()
    else:
        interactive_mode()


if __name__ == "__main__":
    main()
