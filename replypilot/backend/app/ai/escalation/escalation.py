"""Escalation handling module."""

from typing import Dict, Any
from app.models.schemas import IntentEnum


class EscalationHandler:
    """Handle escalation logic."""

    # Intents that always escalate
    HIGH_RISK_INTENTS = {
        IntentEnum.COMPLAINT,
        IntentEnum.REFUND,
        IntentEnum.NEGOTIATION,
    }

    @classmethod
    def should_escalate(
        cls,
        intent: IntentEnum,
        confidence: float,
        threshold: float = 0.5,
    ) -> tuple[bool, str]:
        """
        Determine if conversation should be escalated.

        Always escalate:
        - Complaints, refunds, negotiations
        - Low confidence (< threshold)
        - Ambiguous/unverifiable claims

        Returns:
            tuple of (should_escalate, reason)
        """
        if intent in cls.HIGH_RISK_INTENTS:
            return True, f"High-risk intent: {intent}"

        if confidence < threshold:
            return True, f"Low confidence: {confidence:.2f}"

        return False, ""

    @classmethod
    def get_escalation_reason(cls, intent: IntentEnum) -> str:
        """Get human-readable escalation reason."""
        reasons = {
            IntentEnum.COMPLAINT: "Customer complaint - requires seller review",
            IntentEnum.REFUND: "Refund request - requires seller approval",
            IntentEnum.NEGOTIATION: "Price negotiation - requires seller decision",
        }
        return reasons.get(intent, "Requires seller review")
