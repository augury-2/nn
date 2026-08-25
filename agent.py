"""
SupportNex AI Support Agent
The core agent that processes support tickets end-to-end.
"""

import json
import re
import time
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from enum import Enum
from typing import Optional

from openai import OpenAI

from config import (
    COMPANY_NAME,
    COMPANY_DESCRIPTION,
    SUPPORT_TONE,
    AUTO_RESOLVE_THRESHOLD,
    DRAFT_THRESHOLD,
    RESTRICTED_ACTIONS,
    CATEGORIES,
    CLASSIFICATION_PROMPT,
    RESPONSE_GENERATION_PROMPT,
    ESCALATION_NOTE_PROMPT,
)
from knowledge_store import KnowledgeStore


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
    """Complete result of processing a support ticket."""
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


class SupportAgent:
    """The main AI support agent that processes tickets."""

    def __init__(self):
        self.client = OpenAI()
        self.knowledge_store = KnowledgeStore()
        self.knowledge_store.load_knowledge_base()
        self.model = "gpt-4o-mini"  # Cost-effective for demo; use gpt-4o for production

    def process_ticket(self, ticket_text: str) -> AgentResult:
        """Process a single support ticket through the full pipeline."""
        start_time = time.time()
        timestamp = datetime.now(timezone.utc).isoformat()

        # Step 1: Classify the ticket
        classification = self._classify(ticket_text)

        # Step 2: Safety check — restricted actions always escalate
        if classification.is_restricted:
            escalation_note = self._generate_escalation_note(
                ticket_text, classification, "Restricted action detected"
            )
            processing_time = int((time.time() - start_time) * 1000)
            return AgentResult(
                ticket_text=ticket_text,
                timestamp=timestamp,
                classification=classification,
                action=Action.ESCALATE,
                confidence_score=0.0,
                escalation_note=escalation_note,
                escalation_reason="restricted_action",
                processing_time_ms=processing_time,
            )

        # Step 3: Retrieve relevant knowledge
        knowledge_results = self.knowledge_store.search(
            query=ticket_text,
            n_results=3,
            category_filter=None,  # Search all categories for best recall
        )

        knowledge_sources = [
            {"title": r["title"], "relevance": round(r["relevance_score"], 3)}
            for r in knowledge_results
        ]

        # Format knowledge context for the prompt
        knowledge_context = "\n\n---\n\n".join([
            f"Source: {r['title']}\n{r['content']}"
            for r in knowledge_results
        ])

        # Step 4: Generate response
        response_text, confidence_score, confidence_reasoning = self._generate_response(
            ticket_text, classification, knowledge_context
        )

        # Step 5: Decision engine
        if confidence_score >= AUTO_RESOLVE_THRESHOLD:
            action = Action.AUTO_RESOLVE
        elif confidence_score >= DRAFT_THRESHOLD:
            action = Action.DRAFT_FOR_REVIEW
        else:
            action = Action.ESCALATE

        # Generate escalation note if needed
        escalation_note = None
        escalation_reason = None
        if action == Action.ESCALATE:
            escalation_reason = "low_confidence"
            escalation_note = self._generate_escalation_note(
                ticket_text, classification, f"Low confidence ({confidence_score:.2f})"
            )

        processing_time = int((time.time() - start_time) * 1000)

        return AgentResult(
            ticket_text=ticket_text,
            timestamp=timestamp,
            classification=classification,
            action=action,
            confidence_score=confidence_score,
            response_text=response_text,
            escalation_note=escalation_note,
            escalation_reason=escalation_reason,
            knowledge_sources=knowledge_sources,
            confidence_reasoning=confidence_reasoning,
            processing_time_ms=processing_time,
        )

    def _classify(self, ticket_text: str) -> Classification:
        """Classify the ticket by category, urgency, sentiment, and safety."""
        prompt = CLASSIFICATION_PROMPT.format(
            company_name=COMPANY_NAME,
            company_description=COMPANY_DESCRIPTION,
            categories=", ".join(CATEGORIES),
            restricted_actions=", ".join(RESTRICTED_ACTIONS),
            ticket_text=ticket_text,
        )

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
            max_tokens=200,
        )

        # Parse JSON response
        content = response.choices[0].message.content.strip()
        # Remove markdown code fences if present
        content = re.sub(r"^```json?\s*", "", content)
        content = re.sub(r"\s*```$", "", content)

        try:
            data = json.loads(content)
        except json.JSONDecodeError:
            # Fallback classification
            data = {
                "category": "other",
                "urgency": "medium",
                "sentiment": "neutral",
                "is_restricted": False,
                "reasoning": "Could not parse classification response",
            }

        return Classification(
            category=data.get("category", "other"),
            urgency=data.get("urgency", "medium"),
            sentiment=data.get("sentiment", "neutral"),
            is_restricted=data.get("is_restricted", False),
            reasoning=data.get("reasoning", ""),
        )

    def _generate_response(
        self, ticket_text: str, classification: Classification, knowledge_context: str
    ) -> tuple[str, float, str]:
        """Generate a response and confidence score."""
        prompt = RESPONSE_GENERATION_PROMPT.format(
            company_name=COMPANY_NAME,
            company_description=COMPANY_DESCRIPTION,
            tone=SUPPORT_TONE,
            ticket_text=ticket_text,
            category=classification.category,
            urgency=classification.urgency,
            sentiment=classification.sentiment,
            knowledge_context=knowledge_context,
        )

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=800,
        )

        content = response.choices[0].message.content.strip()

        # Parse response text and confidence JSON
        # Split on the JSON block
        json_match = re.search(r"```json\s*(\{.*?\})\s*```", content, re.DOTALL)

        if json_match:
            response_text = content[:json_match.start()].strip()
            try:
                confidence_data = json.loads(json_match.group(1))
                confidence_score = float(confidence_data.get("confidence_score", 0.5))
                confidence_reasoning = confidence_data.get("confidence_reasoning", "")
            except (json.JSONDecodeError, ValueError):
                confidence_score = 0.5
                confidence_reasoning = "Could not parse confidence assessment"
        else:
            # Try to find JSON without code fences
            json_match2 = re.search(r'\{\s*"confidence_score".*?\}', content, re.DOTALL)
            if json_match2:
                response_text = content[:json_match2.start()].strip()
                try:
                    confidence_data = json.loads(json_match2.group(0))
                    confidence_score = float(confidence_data.get("confidence_score", 0.5))
                    confidence_reasoning = confidence_data.get("confidence_reasoning", "")
                except (json.JSONDecodeError, ValueError):
                    confidence_score = 0.5
                    confidence_reasoning = "Could not parse confidence assessment"
            else:
                response_text = content
                confidence_score = 0.5
                confidence_reasoning = "No confidence block found in response"

        # Clamp confidence score
        confidence_score = max(0.0, min(1.0, confidence_score))

        return response_text, confidence_score, confidence_reasoning

    def _generate_escalation_note(
        self, ticket_text: str, classification: Classification, escalation_reason: str
    ) -> str:
        """Generate an internal note for the human agent receiving the escalation."""
        prompt = ESCALATION_NOTE_PROMPT.format(
            company_name=COMPANY_NAME,
            ticket_text=ticket_text,
            category=classification.category,
            urgency=classification.urgency,
            sentiment=classification.sentiment,
            escalation_reason=escalation_reason,
        )

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
            max_tokens=200,
        )

        return response.choices[0].message.content.strip()
