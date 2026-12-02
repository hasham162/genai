"""Intent definitions and utilities."""

from app.models.schemas import IntentEnum

# Mapping of intent categories
INTENT_CATEGORIES = {
    IntentEnum.PRICE: ["price", "cost", "kitna", "kitni", "kimat"],
    IntentEnum.AVAILABILITY: ["available", "stock", "mein available"],
    IntentEnum.DELIVERY: ["delivery", "shipping", "postage", "kitni die", "kitnay din", "kya hai"],
    IntentEnum.PAYMENT: ["payment", "pay", "cod", "cash", "transfer"],
    IntentEnum.ORDER: ["order", "chahiye", "chaheye", "dena", "send"],
    IntentEnum.COMPLAINT: ["complaint", "issue", "problem", "broken", "damaged"],
    IntentEnum.REFUND: ["refund", "return", "money back", "wapas"],
    IntentEnum.NEGOTIATION: ["discount", "kam kro", "less", "cheap"],
}


def get_intent_keywords(intent: IntentEnum) -> list[str]:
    """Get keywords for an intent."""
    return INTENT_CATEGORIES.get(intent, [])
