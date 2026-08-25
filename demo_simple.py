"""
SupportNex — Simplified Single-File Demo
==========================================
This is a stripped-down version that shows the core logic flow
without ChromaDB or rich formatting. Useful for:
- Quick testing when you don't want to install all dependencies
- Explaining the architecture to prospects on a call
- Recording a simple terminal demo

Requires: pip install openai python-dotenv
"""

import json
import os
import re
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI()

# === KNOWLEDGE BASE (Simplified: just a dict for demo) ===
KNOWLEDGE = {
    "password_reset": "To reset your password: Go to app.acmeplatform.com/login, click 'Forgot Password', enter your email, check inbox for reset link (arrives within 2 minutes). If not received, check spam. If still not received after 5 minutes, contact support for manual reset.",
    "invoice": "To find invoices: Log in > Settings > Billing > Invoice History > Download PDF. Invoices generated on 1st of each month. To add VAT/GST: Settings > Billing > Billing Details. Future invoices auto-include updated details. Past invoices cannot be re-issued.",
    "upgrade": "To upgrade: Settings > Plan & Billing > Change Plan > Select new plan > Confirm. Charged prorated amount for remainder of current cycle. Upgrade takes effect immediately. For Enterprise or 50+ team members: contact sales@acmeplatform.com.",
    "slack_integration": "Slack setup: Settings > Integrations > Slack > Connect > Authorize in Slack > Select channel > Choose events > Allow. Troubleshooting: Ensure admin permissions in Slack. If notifications not appearing, type '/invite @AcmePlatform' in the channel.",
    "cancellation": "To cancel: Settings > Plan & Billing > Cancel Plan > Select reason > Confirm. Account active until end of billing period. Data retained 30 days. Can reactivate during retention window. Annual plans non-refundable but access continues.",
}

RESTRICTED_KEYWORDS = ["refund", "delete my account", "legal", "security breach", "lawyer", "sue", "dispute"]


def find_relevant_knowledge(ticket_text: str) -> str:
    """Simple keyword matching for demo. Production uses vector search."""
    ticket_lower = ticket_text.lower()
    relevant = []

    keyword_map = {
        "password_reset": ["password", "login", "log in", "can't access", "locked out", "credentials"],
        "invoice": ["invoice", "billing", "receipt", "vat", "gst", "payment history"],
        "upgrade": ["upgrade", "change plan", "professional", "enterprise", "starter"],
        "slack_integration": ["slack", "integration", "notifications", "channel"],
        "cancellation": ["cancel", "cancellation", "close account", "end subscription"],
    }

    for key, keywords in keyword_map.items():
        if any(kw in ticket_lower for kw in keywords):
            relevant.append(f"[{key}]: {KNOWLEDGE[key]}")

    return "\n\n".join(relevant) if relevant else "No directly relevant documentation found."


def is_restricted(ticket_text: str) -> bool:
    """Check if ticket involves restricted actions."""
    ticket_lower = ticket_text.lower()
    return any(keyword in ticket_lower for keyword in RESTRICTED_KEYWORDS)


def process_ticket(ticket_text: str) -> dict:
    """Process a single ticket through the full pipeline."""

    print(f"\n{'='*70}")
    print(f"📩 INCOMING TICKET:")
    print(f"   {ticket_text}")
    print(f"{'='*70}")

    # Step 1: Check for restricted actions
    if is_restricted(ticket_text):
        print(f"\n🚫 RESTRICTED ACTION DETECTED — Immediate escalation")
        print(f"   Reason: Ticket contains restricted keywords")
        print(f"   Action: ESCALATE TO HUMAN")
        return {"action": "escalate", "reason": "restricted_action"}

    # Step 2: Retrieve knowledge
    knowledge = find_relevant_knowledge(ticket_text)
    print(f"\n📚 KNOWLEDGE RETRIEVED:")
    print(f"   {knowledge[:200]}...")

    # Step 3: Generate response with confidence
    prompt = f"""You are a support agent for AcmePlatform (a project management SaaS).

TICKET: {ticket_text}

RELEVANT DOCUMENTATION:
{knowledge}

INSTRUCTIONS:
1. Write a helpful response using ONLY the provided documentation.
2. If the documentation doesn't fully answer the question, say what you can and note the limitation.
3. Be friendly and concise.
4. After your response, on a new line write CONFIDENCE: followed by a number 0.0-1.0

CONFIDENCE RULES:
- 0.9-1.0: Documentation directly answers the question completely
- 0.7-0.89: Documentation covers it well but minor uncertainty exists
- 0.5-0.69: Partial answer, some assumptions needed
- Below 0.5: Cannot confidently answer from documentation"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
        max_tokens=500,
    )

    content = response.choices[0].message.content.strip()

    # Extract confidence
    confidence_match = re.search(r"CONFIDENCE:\s*([\d.]+)", content)
    if confidence_match:
        confidence = float(confidence_match.group(1))
        response_text = content[:confidence_match.start()].strip()
    else:
        confidence = 0.5
        response_text = content

    # Step 4: Decision
    print(f"\n📊 CONFIDENCE SCORE: {confidence:.0%}")

    if confidence >= 0.85:
        action = "auto_resolve"
        print(f"✅ DECISION: AUTO-RESOLVE (confidence ≥ 85%)")
    elif confidence >= 0.60:
        action = "draft_for_review"
        print(f"📝 DECISION: DRAFT FOR REVIEW (confidence 60-84%)")
    else:
        action = "escalate"
        print(f"🚨 DECISION: ESCALATE TO HUMAN (confidence < 60%)")

    print(f"\n💬 RESPONSE:")
    print(f"   {response_text}")
    print(f"\n{'─'*70}")

    return {
        "action": action,
        "confidence": confidence,
        "response": response_text,
    }


if __name__ == "__main__":
    print("\n" + "="*70)
    print("  🤖 SupportNex AI Support Agent — Simple Demo")
    print("  Processing sample tickets...")
    print("="*70)

    tickets = [
        "Hi, I can't access my account after changing my password yesterday.",
        "Where can I download my invoice for July? I need it for our accountant.",
        "How do I upgrade from Starter to Professional?",
        "Slack notifications aren't working in our #projects channel.",
        "I want a full refund. This product doesn't work. I'll dispute with my bank.",
    ]

    results = {"auto_resolve": 0, "draft_for_review": 0, "escalate": 0}
    for ticket in tickets:
        result = process_ticket(ticket)
        results[result["action"]] += 1

    print(f"\n{'='*70}")
    print(f"📈 SUMMARY")
    print(f"   Auto-resolved:    {results['auto_resolve']}/{len(tickets)}")
    print(f"   Drafted:          {results['draft_for_review']}/{len(tickets)}")
    print(f"   Escalated:        {results['escalate']}/{len(tickets)}")
    print(f"   Automation rate:  {(results['auto_resolve'] + results['draft_for_review'])/len(tickets):.0%}")
    print(f"{'='*70}\n")
