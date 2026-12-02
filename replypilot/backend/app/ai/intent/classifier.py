"""Intent classification modules."""

import json
import logging
import re
from abc import ABC, abstractmethod
from app.models.schemas import IntentEnum, SlotExtraction
from app.core.llm import get_llm_client
from app.ai.intent.intents import INTENT_CATEGORIES

logger = logging.getLogger(__name__)


class IntentClassifier(ABC):
    """Base class for intent classifiers."""

    @abstractmethod
    async def classify(self, message: str) -> tuple[IntentEnum, float, SlotExtraction]:
        """
        Classify the intent of a message.

        Returns:
            tuple of (intent, confidence_score, slots)
        """
        pass


class LLMIntentClassifier(IntentClassifier):
    """LLM-based intent classifier."""

    def __init__(self):
        """Initialize with LLM client."""
        self.llm = get_llm_client()

    async def classify(self, message: str) -> tuple[IntentEnum, float, SlotExtraction]:
        """Classify using LLM."""
        system_prompt = """You are an AI assistant for Pakistani online sellers.

Your task: Understand customer messages (possibly in Roman Urdu, Urdu+English, or English).

Classify the intent and extract key information.

Intent types:
- price: Customer asking about price
- availability: Customer asking if product is in stock
- delivery: Customer asking about delivery/shipping
- payment: Customer asking about payment methods
- order: Customer wants to place an order
- complaint: Customer has a complaint
- refund: Customer asking for refund/return
- negotiation: Customer asking for discount
- other: Something else

Always respond with JSON only, no additional text."""

        user_message = f"""Analyze this customer message and return JSON:

Message: "{message}"

Return JSON with:
{{
  "intent": "price|availability|delivery|payment|order|complaint|refund|negotiation|other",
  "confidence": 0.0-1.0,
  "slots": {{
    "product": "product name or null",
    "size": "size or null",
    "quantity": number or null,
    "city": "city name or null",
    "color": "color or null"
  }},
  "reasoning": "brief explanation"
}}"""

        json_schema = {
            "type": "object",
            "properties": {
                "intent": {
                    "type": "string",
                    "enum": [
                        "price",
                        "availability",
                        "delivery",
                        "payment",
                        "order",
                        "complaint",
                        "refund",
                        "negotiation",
                        "other",
                    ],
                },
                "confidence": {"type": "number", "minimum": 0, "maximum": 1},
                "slots": {
                    "type": "object",
                    "properties": {
                        "product": {"type": ["string", "null"]},
                        "size": {"type": ["string", "null"]},
                        "quantity": {"type": ["integer", "null"]},
                        "city": {"type": ["string", "null"]},
                        "color": {"type": ["string", "null"]},
                    },
                },
                "reasoning": {"type": "string"},
            },
            "required": ["intent", "confidence", "slots"],
        }

        try:
            response = await self.llm.call(
                system_prompt=system_prompt,
                user_message=user_message,
                json_schema=json_schema,
                temperature=0.3,
            )

            intent = IntentEnum(response["intent"])
            confidence = float(response["confidence"])
            slots_data = response.get("slots", {})
            slots = SlotExtraction(
                product=slots_data.get("product"),
                size=slots_data.get("size"),
                quantity=slots_data.get("quantity"),
                city=slots_data.get("city"),
                color=slots_data.get("color"),
            )

            logger.info(f"✅ LLM classification successful: intent={intent}, confidence={confidence}")
            return intent, confidence, slots

        except Exception as e:
            logger.warning(f"⚠️  OpenAI LLM failed: {e}. Falling back to baseline classifier...")
            # Fallback to baseline
            return await BaselineIntentClassifier().classify(message)


class BaselineIntentClassifier(IntentClassifier):
    """Baseline classifier using keyword matching."""

    async def classify(self, message: str) -> tuple[IntentEnum, float, SlotExtraction]:
        """Classify using keywords."""
        message_lower = message.lower()

        # Score each intent
        scores = {}
        for intent, keywords in INTENT_CATEGORIES.items():
            match_count = sum(1 for kw in keywords if kw in message_lower)
            scores[intent] = match_count

        # Find best matching intent
        best_intent = max(scores, key=scores.get)
        confidence = min(0.5 + (scores[best_intent] * 0.1), 0.9)
        
        # GUARDRAIL: If no keywords matched anything, classify as OTHER with low confidence
        if scores[best_intent] == 0:
            best_intent = IntentEnum.OTHER
            confidence = 0.1  # Very low confidence for unrecognized queries

        # Basic slot extraction
        slots = SlotExtraction()

        # Try to extract product (word boundary matching)
        products = ["shirt", "kurta", "jeans", "dupatta", "shawl", "trousers", "tshirt"]
        for prod in products:
            pattern = r'\b' + re.escape(prod) + r'\b'
            if re.search(pattern, message_lower):
                slots.product = prod.capitalize()
                break

        # Try to extract size (word boundary matching for better accuracy)
        sizes = ["s", "m", "l", "xl", "28", "30", "32", "34", "36"]
        for size in sizes:
            # Match size as standalone word or with common separators
            pattern = r'\b' + re.escape(size) + r'\b'
            if re.search(pattern, message_lower):
                slots.size = size.upper()
                break

        # Try to extract city (word boundary matching) with aliases
        city_aliases = {
            "islamabad": ["islamabad", "isb"],
            "lahore": ["lahore", "lhr"],
            "karachi": ["karachi", "khi"],
            "peshawar": ["peshawar", "pesh"],
            "rawalpindi": ["rawalpindi", "pindi", "rwp"],
            "faisalabad": ["faisalabad", "fsd"],
            "multan": ["multan"],
            "quetta": ["quetta"]
        }
        
        for canonical_city, aliases in city_aliases.items():
            for alias in aliases:
                pattern = r'\b' + re.escape(alias) + r'\b'
                if re.search(pattern, message_lower):
                    slots.city = canonical_city.capitalize()
                    break
            if slots.city:
                break

        return best_intent, confidence, slots
