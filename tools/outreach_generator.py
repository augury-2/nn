#!/usr/bin/env python3
"""
SupportNex Outreach Message Generator
========================================
Generates personalized outreach messages for any prospect.
Supports LinkedIn connection requests, first messages, cold emails,
follow-ups, and response templates — all personalized to the prospect.

Usage:
    python3 tools/outreach_generator.py                     - Interactive mode
    python3 tools/outreach_generator.py --example           - Show all message types with example data
    python3 tools/outreach_generator.py linkedin "Company" "Name" "Title" "signal"
    python3 tools/outreach_generator.py email "Company" "Name" "Title" "signal"
    python3 tools/outreach_generator.py all "Company" "Name" "Title" "signal"
"""

import sys
from textwrap import dedent


# ═══════════════════════════════════════════════════════════════════
# MESSAGE TEMPLATES
# ═══════════════════════════════════════════════════════════════════

def linkedin_connection(company: str, name: str, title: str, signal: str = "") -> str:
    """LinkedIn connection request (300 char limit)."""
    first = name.split()[0]

    if "customer success" in title.lower() or "support" in title.lower():
        return f"Hi {first}, I noticed you're leading CS/support at {company}. I'm building AI agents that handle routine support tickets for B2B SaaS teams — thought there might be overlap with what you're working on. Happy to connect."
    elif "founder" in title.lower() or "ceo" in title.lower():
        return f"Hi {first}, I help B2B SaaS companies automate repetitive support workflows with AI agents. At {company}'s stage this tends to be relevant. Would love to connect."
    elif "cto" in title.lower() or "engineer" in title.lower():
        return f"Hi {first}, I build RAG-based support agents for B2B SaaS — classification, retrieval, confidence scoring, human escalation. Thought it might be interesting given your role at {company}. Happy to connect."
    else:
        return f"Hi {first}, I noticed you're at {company} — I'm building AI support agents specifically for B2B SaaS teams handling repetitive ticket volume. Would be great to connect."


def linkedin_message_1(company: str, name: str, title: str, signal: str = "") -> str:
    """First LinkedIn message after connection accepted."""
    first = name.split()[0]

    # Personalize based on signal
    signal_line = ""
    if signal:
        signal_lower = signal.lower()
        if "hiring" in signal_lower:
            signal_line = f"I noticed {company} is hiring for support — sounds like volume is growing."
        elif "funding" in signal_lower or "raised" in signal_lower:
            signal_line = f"Congrats on the recent funding — usually that means rapid customer growth (and support volume with it)."
        elif "help center" in signal_lower or "knowledge base" in signal_lower:
            signal_line = f"I looked at {company}'s help center — you've built solid documentation, which is actually the key ingredient for AI support automation."
        elif "intercom" in signal_lower or "zendesk" in signal_lower:
            signal_line = f"I noticed {company} uses {signal.split()[0]} — that's one of the tools I integrate with directly."
        else:
            signal_line = f"I was looking at {company} and noticed: {signal}."

    # Personalize based on title
    if "customer success" in title.lower() or "support" in title.lower():
        return dedent(f"""\
            Thanks for connecting, {first}.

            {signal_line}

            Quick question — at {company}'s current scale, what portion of your support tickets would you say are genuinely repetitive? Things like password resets, billing questions, how-to guides, integration help?

            I ask because I've been building AI agents specifically for this category of ticket. The agent reads the incoming message, retrieves the right answer from the company's own docs, and either resolves it or drafts a response for the team to approve. Complex or risky cases go straight to a human.

            Not pitching anything — genuinely curious whether this is a pain point right now or if you've got it handled.""").strip()

    elif "founder" in title.lower() or "ceo" in title.lower() or "coo" in title.lower():
        return dedent(f"""\
            Thanks for connecting, {first}.

            {signal_line}

            I've been studying how B2B SaaS companies at your stage handle support scaling. The common pattern: hire another agent every time volume goes up, which works but gets expensive fast.

            I'm building an alternative — AI agents that handle routine tickets (password resets, billing Qs, integration help) using your existing knowledge base, while escalating anything complex to your team.

            Is support headcount something you're thinking about right now, or is it already well-solved at {company}?""").strip()

    elif "cto" in title.lower():
        return dedent(f"""\
            Thanks for connecting, {first}.

            {signal_line}

            Quick technical question — has your team explored using RAG-based agents for tier-1 support resolution? I've built a pipeline (classification → vector retrieval → response generation → confidence scoring → escalation routing) specifically for B2B SaaS support workflows.

            Curious whether this is something {company}'s engineering team has considered building internally or if support automation is lower on the priority list.""").strip()

    else:
        return dedent(f"""\
            Thanks for connecting, {first}.

            {signal_line}

            I work with B2B SaaS teams on one specific problem: repetitive support tickets consuming time that could go to higher-value work.

            The approach — an AI agent trained on your company's documentation handles predictable requests and escalates everything else to humans immediately.

            Is support efficiency on your radar at {company} right now?""").strip()


def linkedin_followup_1(company: str, name: str, **kwargs) -> str:
    """Follow-up if no reply after 4-5 days."""
    first = name.split()[0]
    return dedent(f"""\
        Hi {first}, no worries if the timing isn't right.

        I put together a quick 2-minute demo showing how the AI agent handles five common ticket types — classifies them, retrieves the answer, scores its confidence, and decides whether to resolve or escalate. All using the company's own knowledge base.

        Would it be useful if I shared the video? No call needed — just a link you can watch whenever.""").strip()


def linkedin_followup_2(company: str, name: str, **kwargs) -> str:
    """Final follow-up if no reply after another 5-7 days."""
    first = name.split()[0]
    return dedent(f"""\
        Hey {first}, last note from me on this.

        If support automation isn't a priority right now, totally understood. If it becomes relevant in the future, I'm easy to find.

        One thing that might be useful regardless: I can do a quick analysis of any SaaS company's public help center and estimate what % of their ticket categories are automatable. Takes 10 minutes. No cost. Let me know if that would be interesting.""").strip()


def cold_email_1(company: str, name: str, title: str, signal: str = "") -> dict:
    """First cold email — subject + body."""
    first = name.split()[0]

    # Subject line options
    subjects = [
        f"{company} support — quick question",
        f"Repetitive tickets at {company}",
        f"{first}, support automation question",
    ]

    signal_line = ""
    if signal:
        signal_lower = signal.lower()
        if "hiring" in signal_lower:
            signal_line = f"I noticed {company} is hiring support agents — usually that means volume is growing faster than the team can handle."
        elif "help center" in signal_lower:
            signal_line = f"I was looking at {company}'s help center and noticed you support a broad product surface — integrations, billing, user management."
        elif "funding" in signal_lower:
            signal_line = f"Congrats on the recent raise — growth usually means support volume grows with it."
        else:
            signal_line = f"I was looking at {company} and noticed: {signal}."
    else:
        signal_line = f"I was looking at {company}'s product and noticed you likely have meaningful repetitive support volume — billing questions, how-tos, integration setup, account issues."

    body = dedent(f"""\
        Hi {first},

        {signal_line}

        Companies at your scale typically see 40–60% of support tickets falling into repetitive categories — questions where the answer already exists in documentation but still requires a human to read, search, and type the response.

        I build AI support agents specifically for B2B SaaS companies that handle this category — classifying requests, retrieving answers from your own knowledge base, and resolving or escalating based on confidence scoring.

        Would it be useful to see a 2-minute demo? I can send a video — no call needed.

        Best,
        [Your Name]
        SupportNex""").strip()

    return {"subjects": subjects, "body": body}


def cold_email_followup_1(company: str, name: str, **kwargs) -> dict:
    """Follow-up email (Day 3)."""
    first = name.split()[0]
    return {
        "subject": "Re: [previous subject]",
        "body": dedent(f"""\
            Hi {first},

            Quick follow-up. Here's the specific workflow:

            1. Ticket comes in
            2. AI classifies intent (billing, technical, account, etc.)
            3. Retrieves the relevant approved answer from your docs
            4. Scores its confidence
            5. High confidence → resolves automatically
            6. Medium → drafts response for human to approve
            7. Low or risky → escalates immediately with full context

            The system deploys in 14 days using your existing support tool.

            Worth a 15-minute call to see if this fits {company}'s situation?

            [Your Name]""").strip()
    }


def cold_email_followup_2(company: str, name: str, **kwargs) -> dict:
    """Value-add follow-up (Day 8)."""
    first = name.split()[0]
    return {
        "subject": "Re: [previous subject]",
        "body": dedent(f"""\
            Hi {first},

            I took a quick look at {company}'s public help center and identified several FAQ categories that are likely generating repetitive tickets.

            Based on the pattern, I'd estimate 35–55% of your inbound support volume falls into categories where an AI agent could resolve or draft responses autonomously.

            Happy to share the full analysis on a quick call, or I can send it in writing if easier.

            [Your Name]""").strip()
    }


def cold_email_breakup(company: str, name: str, **kwargs) -> dict:
    """Breakup email (Day 15)."""
    first = name.split()[0]
    return {
        "subject": "Re: [previous subject]",
        "body": dedent(f"""\
            Hi {first},

            I'll assume the timing isn't right. No problem at all.

            If support volume or response time becomes a pain point down the road, I'm easy to find — just reply to this thread.

            One last thought: the biggest mistake I see SaaS companies make with AI support is starting with a generic chatbot instead of a purpose-built agent trained on their specific documentation. If you ever evaluate options, that's the key distinction.

            Best of luck with {company}.

            [Your Name]""").strip()
    }


# ═══════════════════════════════════════════════════════════════════
# OUTPUT FORMATTING
# ═══════════════════════════════════════════════════════════════════

def print_message(label: str, content, border_char: str = "─"):
    """Print a formatted message block."""
    print(f"\n  {border_char * 60}")
    print(f"  📨 {label}")
    print(f"  {border_char * 60}\n")

    if isinstance(content, dict):
        if "subjects" in content:
            print("  Subject options:")
            for i, s in enumerate(content["subjects"], 1):
                print(f"    {i}. {s}")
            print()
        elif "subject" in content:
            print(f"  Subject: {content['subject']}\n")
        print(f"  {content['body']}")
    else:
        print(f"  {content}")
    print()


def generate_all(company: str, name: str, title: str, signal: str = ""):
    """Generate and display all message types."""
    print(f"\n{'═' * 65}")
    print(f"  OUTREACH MESSAGES FOR: {name} @ {company}")
    print(f"  Title: {title}")
    if signal:
        print(f"  Signal: {signal}")
    print(f"{'═' * 65}")

    # LinkedIn
    print_message("LINKEDIN CONNECTION REQUEST (≤300 chars)",
                  linkedin_connection(company, name, title, signal))

    chars = len(linkedin_connection(company, name, title, signal))
    print(f"  [{chars} characters — {'✅ within limit' if chars <= 300 else '⚠️ TOO LONG, shorten!'}]")

    print_message("LINKEDIN MESSAGE #1 (After accepted)",
                  linkedin_message_1(company, name, title, signal))

    print_message("LINKEDIN FOLLOW-UP #1 (Day 4-5, no reply)",
                  linkedin_followup_1(company, name))

    print_message("LINKEDIN FOLLOW-UP #2 (Day 10-12, final)",
                  linkedin_followup_2(company, name))

    # Email
    print_message("COLD EMAIL #1 (First touch)",
                  cold_email_1(company, name, title, signal))

    print_message("COLD EMAIL FOLLOW-UP #1 (Day 3)",
                  cold_email_followup_1(company, name))

    print_message("COLD EMAIL FOLLOW-UP #2 (Day 8, value-add)",
                  cold_email_followup_2(company, name))

    print_message("COLD EMAIL BREAKUP (Day 15)",
                  cold_email_breakup(company, name))

    print(f"\n{'═' * 65}")
    print(f"  Total: 7 messages generated for {name} @ {company}")
    print(f"  Copy, personalize the first line if needed, and send.")
    print(f"{'═' * 65}\n")


def interactive_mode():
    """Interactively generate messages."""
    print("\n" + "=" * 60)
    print("  SupportNex Outreach Generator")
    print("=" * 60 + "\n")

    company = input("  Company name: ").strip() or "Acme"
    name = input("  Contact full name: ").strip() or "Jane Smith"
    title = input("  Title (e.g., VP Customer Success): ").strip() or "Head of Support"
    signal = input("  Signal/observation (optional): ").strip()

    print("\n  What to generate?")
    print("    1. All messages (LinkedIn + Email sequence)")
    print("    2. LinkedIn only")
    print("    3. Email only")
    choice = input("\n  Choice [1]: ").strip() or "1"

    if choice == "2":
        print_message("CONNECTION REQUEST", linkedin_connection(company, name, title, signal))
        print_message("MESSAGE #1", linkedin_message_1(company, name, title, signal))
        print_message("FOLLOW-UP #1", linkedin_followup_1(company, name))
        print_message("FOLLOW-UP #2", linkedin_followup_2(company, name))
    elif choice == "3":
        print_message("EMAIL #1", cold_email_1(company, name, title, signal))
        print_message("FOLLOW-UP #1", cold_email_followup_1(company, name))
        print_message("FOLLOW-UP #2", cold_email_followup_2(company, name))
        print_message("BREAKUP", cold_email_breakup(company, name))
    else:
        generate_all(company, name, title, signal)


def main():
    args = sys.argv[1:]

    if not args:
        interactive_mode()
        return

    if args[0] == "--example":
        generate_all("BuildKit", "Sarah Chen", "VP Customer Success", "hiring support specialist")
        return

    # CLI mode: outreach_generator.py <type> "Company" "Name" "Title" ["signal"]
    if len(args) >= 4:
        msg_type = args[0].lower()
        company = args[1]
        name = args[2]
        title = args[3]
        signal = args[4] if len(args) > 4 else ""

        if msg_type == "linkedin":
            print_message("CONNECTION", linkedin_connection(company, name, title, signal))
            print_message("MESSAGE #1", linkedin_message_1(company, name, title, signal))
            print_message("FOLLOW-UP #1", linkedin_followup_1(company, name))
            print_message("FOLLOW-UP #2", linkedin_followup_2(company, name))
        elif msg_type == "email":
            print_message("EMAIL #1", cold_email_1(company, name, title, signal))
            print_message("FOLLOW-UP #1", cold_email_followup_1(company, name))
            print_message("FOLLOW-UP #2", cold_email_followup_2(company, name))
            print_message("BREAKUP", cold_email_breakup(company, name))
        elif msg_type == "all":
            generate_all(company, name, title, signal)
        else:
            print(f"Unknown type: {msg_type}. Use: linkedin, email, or all")
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
