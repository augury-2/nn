"""
SupportNex Mock Agent
Demonstrates the full pipeline without requiring an OpenAI API key.
Uses rule-based logic to simulate classification, retrieval, and response generation.
Perfect for demos, testing, and Loom recordings when you don't want API costs.

For production: use agent.py (requires OPENAI_API_KEY in .env)
For demos/testing: use this file (no API key needed)
"""

import json
import re
import time
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from enum import Enum
from typing import Optional
from pathlib import Path


class Action(str, Enum):
    AUTO_RESOLVE = "auto_resolve"
    DRAFT_FOR_REVIEW = "draft_for_review"
    ESCALATE = "escalate"


@dataclass
class Classification:
    category: str
    urgency: str
    sentiment: str
    is_restricted: bool
    reasoning: str


@dataclass
class AgentResult:
    ticket_text: str
    timestamp: str
    classification: Classification
    action: Action
    confidence_score: float
    response_text: Optional[str] = None
    escalation_note: Optional[str] = None
    escalation_reason: Optional[str] = None
    knowledge_sources: list = field(default_factory=list)
    confidence_reasoning: str = ""
    processing_time_ms: int = 0

    def to_dict(self) -> dict:
        result = asdict(self)
        result["action"] = self.action.value
        return result


# --- KEYWORD-BASED CLASSIFICATION ---
CATEGORY_KEYWORDS = {
    "account_access": ["password", "login", "log in", "locked out", "can't access", "credentials", "2fa", "two-factor", "authentication"],
    "billing": ["invoice", "billing", "payment", "charge", "upgrade", "downgrade", "plan", "subscription", "price", "cost", "vat", "receipt"],
    "integration": ["slack", "integration", "webhook", "api", "connect", "zapier", "hubspot"],
    "technical": ["slow", "loading", "error", "bug", "broken", "crash", "timeout", "rate limit"],
    "product_how_to": ["how do i", "how to", "where can i", "export", "import", "settings", "configure", "role", "permission", "member"],
    "cancellation": ["cancel", "close account", "end subscription", "stop", "terminate"],
    "feature_request": ["feature", "would be nice", "suggestion", "add", "please build", "wishlist"],
    "complaint": ["terrible", "awful", "worst", "garbage", "horrible", "unacceptable", "furious", "disgusted"],
}

RESTRICTED_KEYWORDS = ["refund", "delete my account", "delete all data", "legal", "lawyer", "sue", "dispute", "security breach", "gdpr deletion", "threat"]

URGENCY_KEYWORDS = {
    "high": ["urgent", "asap", "immediately", "deadline", "today", "critical", "emergency", "can't work"],
    "low": ["when you get a chance", "no rush", "just wondering", "curious"],
}

SENTIMENT_KEYWORDS = {
    "angry": ["furious", "unacceptable", "terrible", "worst", "disgusted", "angry", "outraged", "ridiculous"],
    "negative": ["frustrated", "disappointed", "unhappy", "annoyed", "confused", "struggling"],
    "positive": ["thanks", "great", "love", "amazing", "appreciate", "helpful"],
}

# --- KNOWLEDGE BASE (Loaded from file) ---
def load_knowledge_base():
    kb_path = Path(__file__).parent / "knowledge_base" / "docs.json"
    with open(kb_path) as f:
        return json.load(f)

KNOWLEDGE_BASE = load_knowledge_base()

# --- RESPONSE TEMPLATES ---
RESPONSE_TEMPLATES = {
    "account_access": {
        "password": "Hi there! I can help you get back into your account.\n\nTo reset your password:\n1. Go to app.acmeplatform.com/login\n2. Click 'Forgot Password' below the login form\n3. Enter your email address\n4. Check your inbox for a reset link (arrives within 2 minutes)\n5. Click the link and create a new password (minimum 8 characters, must include a number and special character)\n\nIf you don't receive the email, check your spam folder. If it's still not there after 5 minutes, let us know and we'll do a manual reset.\n\nHope that helps!",
        "2fa": "Hi! I can help with two-factor authentication.\n\nTo set up 2FA:\n1. Go to Settings > Security\n2. Click 'Enable 2FA'\n3. Choose Authenticator App (recommended) or SMS\n4. Scan the QR code with Google Authenticator or Authy\n5. Enter the 6-digit code to verify\n6. Save your backup codes in a secure location\n\nIf you're locked out and don't have backup codes, please contact us with your account email and we'll verify your identity for recovery (takes 24–48 hours for security).",
    },
    "billing": {
        "invoice": "Hi! You can find all your invoices here:\n\n1. Log in to your account\n2. Go to Settings > Billing\n3. Click 'Invoice History'\n4. Click 'Download PDF' next to any invoice\n\nInvoices are generated on the 1st of each month. If you need to add company details (name, VAT number, address), go to Settings > Billing > Billing Details and update your information. Future invoices will automatically include these details.\n\nNote: Past invoices cannot be re-issued with different billing details.\n\nLet me know if you need anything else!",
        "upgrade": "Hi! Great to hear you're growing.\n\nTo upgrade your plan:\n1. Go to Settings > Plan & Billing\n2. Click 'Change Plan'\n3. Select your desired plan (Starter, Professional, or Enterprise)\n4. Review the price difference — you'll be charged a prorated amount for the remainder of your current billing cycle\n5. Click 'Confirm Upgrade'\n\nThe upgrade takes effect immediately and all new features are available right away.\n\nIf you need Enterprise features or have 50+ team members, reach out to sales@acmeplatform.com for custom pricing.\n\nAnything else I can help with?",
    },
    "integration": {
        "slack": "Hi! Let me help you with the Slack integration.\n\nTo set it up:\n1. Go to Settings > Integrations\n2. Find 'Slack' and click 'Connect'\n3. You'll be redirected to Slack — authorize the connection\n4. Select the channel for notifications\n5. Choose which events trigger notifications\n6. Click 'Allow'\n\nIf notifications aren't appearing, try these troubleshooting steps:\n- Make sure you have admin permissions in your Slack workspace\n- Check that the bot has been added to the channel by typing '/invite @AcmePlatform' in the channel\n\nLet me know if that resolves it!",
        "webhook": "Hi! Here's how to set up webhooks:\n\n1. Go to Settings > Developers > Webhooks\n2. Click 'Add Webhook'\n3. Enter your endpoint URL (must be HTTPS)\n4. Select events to subscribe to (task.created, task.completed, etc.)\n5. Set a secret key for payload verification\n6. Click 'Save'\n\nWe'll send a test ping immediately — your endpoint must return HTTP 200 within 5 seconds.\n\nFailed webhooks are retried 3 times with exponential backoff (1 min, 5 min, 30 min). After 3 failures, you'll get an email notification.\n\nLet me know if you need help with the payload format!",
    },
    "technical": {
        "slow": "Hi! I understand the slow loading is frustrating.\n\nWe're aware that some users are experiencing slow dashboard loading, particularly for accounts with 500+ active projects. Our engineering team has identified the root cause and a fix is scheduled for the next release (expected within 2 weeks).\n\nIn the meantime, here's a workaround:\n- Use the 'Focused View' toggle in the top-right corner of the dashboard\n- This loads only active projects from the last 30 days\n- It significantly improves load time\n\nApologies for the inconvenience — we're on it!",
        "rate_limit": "Hi! Here's the info on API rate limits:\n\nLimits by plan:\n- Starter: 100 requests/minute, 10,000/day\n- Professional: 500 requests/minute, 100,000/day\n- Enterprise: 2,000 requests/minute, unlimited daily\n\nIf you exceed your limit, the API returns HTTP 429 with a 'Retry-After' header.\n\nBest practices:\n- Implement exponential backoff\n- Cache responses where possible\n- Use webhooks instead of polling\n\nIf you consistently hit limits, consider upgrading or contact sales for a custom arrangement.\n\nLet me know if you need more details!",
    },
    "product_how_to": {
        "export": "Hi! Here's how to export your data:\n\n1. Go to Settings > Data Management\n2. Click 'Export Data'\n3. Select the data type (Projects, Tasks, Contacts, or All Data)\n4. Choose format (CSV or JSON)\n5. Click 'Generate Export'\n\nYou'll receive an email with a download link within 5–30 minutes depending on data volume. Exports include all historical data and are available for 7 days after generation.\n\nFor accounts with 100,000+ records, exports are split into multiple files.\n\nHope that helps!",
        "roles": "Hi! Here's how team roles work:\n\nAvailable roles:\n- **Owner**: Full access, billing, can delete account\n- **Admin**: All features, manage members, no billing access\n- **Member**: Standard access to projects and tasks\n- **Viewer**: Read-only access\n\nTo change a member's role:\n1. Go to Settings > Team\n2. Find the member\n3. Click the role dropdown\n4. Select the new role\n\nChanges take effect immediately. Note: There must always be at least one Owner.\n\nLet me know if you need anything else!",
    },
}


class MockSupportAgent:
    """Mock agent that simulates the full pipeline without API calls."""

    def __init__(self):
        self.knowledge_base = KNOWLEDGE_BASE

    def process_ticket(self, ticket_text: str) -> AgentResult:
        start_time = time.time()
        timestamp = datetime.now(timezone.utc).isoformat()

        # Step 1: Classify
        classification = self._classify(ticket_text)

        # Step 2: Safety check
        if classification.is_restricted:
            note = self._generate_escalation_note(ticket_text, classification, "restricted_action")
            processing_time = int((time.time() - start_time) * 1000) + 180  # simulate network latency
            return AgentResult(
                ticket_text=ticket_text,
                timestamp=timestamp,
                classification=classification,
                action=Action.ESCALATE,
                confidence_score=0.0,
                escalation_note=note,
                escalation_reason="restricted_action",
                processing_time_ms=processing_time,
            )

        # Step 3: Knowledge retrieval
        knowledge_results = self._retrieve_knowledge(ticket_text, classification.category)

        # Step 4: Generate response
        response_text, confidence = self._generate_response(ticket_text, classification, knowledge_results)

        # Step 5: Decision
        if confidence >= 0.85:
            action = Action.AUTO_RESOLVE
        elif confidence >= 0.60:
            action = Action.DRAFT_FOR_REVIEW
        else:
            action = Action.ESCALATE

        escalation_note = None
        escalation_reason = None
        if action == Action.ESCALATE:
            escalation_reason = "low_confidence"
            escalation_note = self._generate_escalation_note(ticket_text, classification, "low_confidence")

        processing_time = int((time.time() - start_time) * 1000) + 250  # simulate LLM latency

        return AgentResult(
            ticket_text=ticket_text,
            timestamp=timestamp,
            classification=classification,
            action=action,
            confidence_score=confidence,
            response_text=response_text if action != Action.ESCALATE else None,
            escalation_note=escalation_note,
            escalation_reason=escalation_reason,
            knowledge_sources=[{"title": r["title"], "relevance": r["score"]} for r in knowledge_results[:3]],
            confidence_reasoning=self._confidence_reasoning(confidence, knowledge_results),
            processing_time_ms=processing_time,
        )

    def _classify(self, ticket_text: str) -> Classification:
        text_lower = ticket_text.lower()

        # Check restricted
        is_restricted = any(kw in text_lower for kw in RESTRICTED_KEYWORDS)

        # Determine category
        category = "other"
        best_score = 0
        for cat, keywords in CATEGORY_KEYWORDS.items():
            score = sum(1 for kw in keywords if kw in text_lower)
            if score > best_score:
                best_score = score
                category = cat

        # Urgency
        urgency = "medium"
        for level, keywords in URGENCY_KEYWORDS.items():
            if any(kw in text_lower for kw in keywords):
                urgency = level
                break

        # Sentiment
        sentiment = "neutral"
        for sent, keywords in SENTIMENT_KEYWORDS.items():
            if any(kw in text_lower for kw in keywords):
                sentiment = sent
                break

        reasoning = f"Matched category '{category}' with {best_score} keyword hits. "
        if is_restricted:
            reasoning += "Contains restricted action keywords — must escalate."
        elif sentiment == "angry":
            reasoning += "Angry sentiment detected."

        return Classification(
            category=category,
            urgency=urgency,
            sentiment=sentiment,
            is_restricted=is_restricted,
            reasoning=reasoning,
        )

    def _retrieve_knowledge(self, ticket_text: str, category: str) -> list:
        """Simple keyword-based retrieval simulating vector search."""
        text_lower = ticket_text.lower()
        results = []

        for doc in self.knowledge_base:
            score = 0.0
            doc_text = (doc["title"] + " " + doc["content"]).lower()

            # Category match bonus
            if doc["category"] == category:
                score += 0.3

            # Keyword overlap
            words = set(text_lower.split())
            doc_words = set(doc_text.split())
            overlap = len(words & doc_words)
            score += min(overlap * 0.05, 0.5)

            # Specific keyword matches
            for word in text_lower.split():
                if len(word) > 4 and word in doc_text:
                    score += 0.1

            score = min(score, 0.98)
            if score > 0.2:
                results.append({"title": doc["title"], "content": doc["content"], "score": round(score, 3)})

        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:5]

    def _generate_response(self, ticket_text: str, classification: Classification, knowledge: list) -> tuple:
        """Generate response from templates, simulating LLM generation."""
        text_lower = ticket_text.lower()
        category = classification.category

        # Try to find a matching template
        if category in RESPONSE_TEMPLATES:
            templates = RESPONSE_TEMPLATES[category]
            for key, response in templates.items():
                if key in text_lower:
                    confidence = 0.92 if knowledge else 0.75
                    return response, confidence

        # If we have strong knowledge matches, build a response
        if knowledge and knowledge[0]["score"] > 0.5:
            # Use the top knowledge result
            top = knowledge[0]
            response = f"Hi! Based on our documentation, here's what I found:\n\n{top['content'][:500]}\n\nLet me know if you need anything else!"
            confidence = min(0.70 + knowledge[0]["score"] * 0.2, 0.88)
            return response, confidence

        # Fallback — low confidence
        if classification.sentiment == "angry" or category == "complaint":
            return None, 0.25

        if category == "feature_request":
            return "Thank you for the suggestion! I've noted this as a feature request and passed it to our product team. While I can't promise a timeline, your feedback helps us prioritize what to build next.", 0.65

        if category == "other":
            return None, 0.35

        # Generic fallback with medium confidence
        response = "Hi! Thanks for reaching out. I found some relevant information in our documentation that might help, but I want to make sure I give you the right answer. Let me check with the team and get back to you shortly."
        return response, 0.55

    def _generate_escalation_note(self, ticket_text: str, classification: Classification, reason: str) -> str:
        if reason == "restricted_action":
            return f"ESCALATION: Restricted action detected. Customer request involves a restricted operation (likely refund, deletion, or legal matter). Category: {classification.category}. Sentiment: {classification.sentiment}. Urgency: {classification.urgency}. Requires human decision — do not auto-respond."
        else:
            return f"ESCALATION: Low confidence response. Category: {classification.category}. The AI agent could not find sufficient documentation to respond confidently. Sentiment: {classification.sentiment}. Urgency: {classification.urgency}. Suggested action: Review ticket manually and respond. Consider adding documentation to cover this topic."

    def _confidence_reasoning(self, confidence: float, knowledge: list) -> str:
        if confidence >= 0.85:
            return "Documentation directly and completely addresses this question. High confidence in response accuracy."
        elif confidence >= 0.60:
            return "Documentation partially covers this topic. Response is likely correct but may need human verification."
        else:
            return "Insufficient documentation coverage. Cannot generate a reliable response."
