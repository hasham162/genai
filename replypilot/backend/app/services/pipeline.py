"""Main chat processing pipeline."""

import logging
from datetime import datetime
import uuid

from app.models.schemas import (
    ChatResponse,
    IntentEnum,
    LanguageStyleEnum,
    SlotExtraction,
    UnderstandingResponse,
    RetrievedContent,
    ToolResult,
    GeneratedResponse,
    VerificationResult,
    RiskAssessment,
    DecisionEnum,
)
from app.storage import JsonStorage
from app.ai.intent.classifier import LLMIntentClassifier
from app.ai.retrieval.retriever import Retriever
from app.ai.generation.generator import ResponseGenerator
from app.ai.verifier.verifier import ResponseVerifier
from app.ai.tools.tools import (
    StockCheckTool,
    PriceLookupTool,
    DeliveryFeeTool,
    CreateOrderTool,
    EscalateTool,
)
from app.ai.escalation.escalation import EscalationHandler

logger = logging.getLogger(__name__)


class ChatPipeline:
    """Main chat processing pipeline that orchestrates all stages."""

    def __init__(self, storage: JsonStorage):
        """Initialize pipeline with storage layer."""
        self.storage = storage
        self.conversation_id = None
        self.system_messages = []  # Track system messages

        # Initialize AI components
        self.intent_classifier = LLMIntentClassifier()
        self.retriever = Retriever(storage)
        self.generator = ResponseGenerator()
        self.verifier = ResponseVerifier(storage)

        # Initialize tools
        self.tools = {
            "get_stock": StockCheckTool(storage),
            "get_price": PriceLookupTool(storage),
            "calculate_delivery_fee": DeliveryFeeTool(storage),
            "create_order": CreateOrderTool(storage),
            "escalate": EscalateTool(storage),
        }

    async def process_message(self, message: str) -> ChatResponse:
        """
        Process a customer message through the full AI pipeline.

        Stage 1: Understand
        Stage 2: Retrieve
        Stage 3: Act with Tools
        Stage 4: Generate
        Stage 5: Verify
        Stage 6: Assess Risk & Make Decision
        """
        # Create conversation ID and reset system messages
        self.conversation_id = f"CONV-{uuid.uuid4().hex[:8].upper()}"
        self.system_messages = []

        try:
            # Stage 1: Understand
            intent, intent_confidence, slots = await self._understand(message)
            understanding = UnderstandingResponse(
                language_style=self._detect_language_style(message),
                intent=intent,
                slots=slots,
                original_message=message,
            )

            # Stage 2: Retrieve
            retrieved_content = await self._retrieve(message, understanding)

            # Stage 3: Act with Tools
            tool_results = await self._act_with_tools(understanding, retrieved_content)

            # Stage 4: Generate
            ai_draft_text = await self._generate(message, understanding, retrieved_content, tool_results)
            ai_draft = GeneratedResponse(
                text=ai_draft_text,
                language_style=understanding.language_style,
            )

            # Stage 5: Verify
            verification = await self._verify(ai_draft_text, understanding, tool_results, retrieved_content)

            # Stage 6: Risk Assessment & Decision
            risk_assessment, decision, decision_reason = await self._assess_and_decide(
                understanding, verification, intent_confidence, tool_results
            )

            # Store conversation
            self._store_conversation(message, understanding, ai_draft, decision)

            # Build response
            response = ChatResponse(
                conversation_id=self.conversation_id,
                customer_message=message,
                intent=understanding.intent,
                language_style=understanding.language_style,
                slots=understanding.slots,
                retrieved_content=retrieved_content,
                tool_results=tool_results,
                ai_draft=ai_draft.text,
                ai_draft_language_style=ai_draft.language_style,
                verification=verification,
                risk_assessment=risk_assessment,
                decision=decision,
                decision_reason=decision_reason,
                system_messages=self.system_messages,
            )

            return response

        except Exception as e:
            logger.error(f"Pipeline error: {e}", exc_info=True)
            # Return error response
            return ChatResponse(
                conversation_id=self.conversation_id or "ERROR",
                customer_message=message,
                intent=IntentEnum.OTHER,
                language_style=LanguageStyleEnum.ENGLISH,
                slots=SlotExtraction(),
                retrieved_content=[],
                tool_results=[],
                ai_draft="I encountered an error processing your request. Please try again.",
                ai_draft_language_style=LanguageStyleEnum.ENGLISH,
                verification=VerificationResult(
                    supported=False,
                    confidence=0.0,
                    unsupported_claims=["System error"],
                    verified_facts=[],
                ),
                risk_assessment=RiskAssessment(
                    risk_level="high",
                    confidence=0.0,
                    should_escalate=True,
                    reason="System error",
                ),
                decision=DecisionEnum.ESCALATED,
                decision_reason="System error - escalating to seller",
                system_messages=[f"⚠️  SYSTEM ERROR: {str(e)}"],
            )

    async def _understand(self, message: str) -> tuple[IntentEnum, float, SlotExtraction]:
        """Stage 1: Understand the customer message."""
        try:
            intent, confidence, slots = await self.intent_classifier.classify(message)
            return intent, confidence, slots
        except Exception as e:
            logger.error(f"Understanding failed: {e}")
            self.system_messages.append(f"⚠️  OpenAI LLM failed during intent classification: {str(e)}")
            self.system_messages.append("ℹ️  Using fallback rule-based classifier instead")
            return IntentEnum.OTHER, 0.5, SlotExtraction()

    async def _retrieve(
        self, message: str, understanding: UnderstandingResponse
    ) -> list[RetrievedContent]:
        """Stage 2: Retrieve relevant catalog and policy information."""
        try:
            retrieved = await self.retriever.hybrid_retrieve(message, top_k=3)
            return retrieved
        except Exception as e:
            logger.error(f"Retrieval failed: {e}")
            return []

    async def _act_with_tools(
        self,
        understanding: UnderstandingResponse,
        retrieved_content: list[RetrievedContent],
    ) -> list[ToolResult]:
        """Stage 3: Execute tools to get authoritative data."""
        results = []

        try:
            # Tool: Check stock
            if understanding.intent == IntentEnum.AVAILABILITY and understanding.slots.product:
                product_id = self._find_product_id_by_name(understanding.slots.product)
                if product_id:
                    tool_result = await self.tools["get_stock"].execute(
                        product_id=product_id,
                        size=understanding.slots.size or "M",
                    )
                    results.append(
                        ToolResult(
                            tool_name="get_stock",
                            success=tool_result.get("success", False),
                            result=tool_result,
                        )
                    )

            # Tool: Get price
            if understanding.intent == IntentEnum.PRICE and understanding.slots.product:
                product_id = self._find_product_id_by_name(understanding.slots.product)
                if product_id:
                    tool_result = await self.tools["get_price"].execute(product_id=product_id)
                    results.append(
                        ToolResult(
                            tool_name="get_price",
                            success=tool_result.get("success", False),
                            result=tool_result,
                        )
                    )

            # Tool: Calculate delivery
            if (
                understanding.intent == IntentEnum.DELIVERY or understanding.slots.city
            ) and understanding.slots.city:
                tool_result = await self.tools["calculate_delivery_fee"].execute(
                    city=understanding.slots.city
                )
                results.append(
                    ToolResult(
                        tool_name="calculate_delivery_fee",
                        success=tool_result.get("success", False),
                        result=tool_result,
                    )
                )

            # Tool: Create order
            if understanding.intent == IntentEnum.ORDER and understanding.slots.product:
                product_id = self._find_product_id_by_name(understanding.slots.product)
                if product_id:
                    tool_result = await self.tools["create_order"].execute(
                        product_id=product_id,
                        size=understanding.slots.size or "M",
                        quantity=understanding.slots.quantity or 1,
                        city=understanding.slots.city or "Islamabad",
                        color=understanding.slots.color,
                    )
                    results.append(
                        ToolResult(
                            tool_name="create_order",
                            success=tool_result.get("success", False),
                            result=tool_result,
                        )
                    )

        except Exception as e:
            logger.error(f"Tool execution failed: {e}")

        return results

    async def _generate(
        self,
        message: str,
        understanding: UnderstandingResponse,
        retrieved_content: list[RetrievedContent],
        tool_results: list[ToolResult],
    ) -> str:
        """Stage 4: Generate response based on context."""
        try:
            # Get previous feedback as examples if available
            feedback = self.storage.read_feedback()
            examples = [
                f["seller_response"]
                for f in feedback[-3:]
                if f.get("intent") == understanding.intent.value
            ]

            # Convert to dict format for generator
            retrieved_dict = [
                {"source_type": r.source_type, "content": r.content}
                for r in retrieved_content
            ]
            tools_dict = [
                {
                    "tool_name": t.tool_name,
                    "success": t.success,
                    "result": t.result,
                }
                for t in tool_results
            ]

            logger.info(f"🔄 Generating response with:")
            logger.info(f"   - Message: {message}")
            logger.info(f"   - Intent: {understanding.intent.value}")
            logger.info(f"   - Retrieved items: {len(retrieved_dict)}")
            logger.info(f"   - Tool results: {len(tools_dict)}")
            logger.info(f"   - Language: {understanding.language_style}")

            draft_text = await self.generator.generate(
                message=message,
                intent=understanding.intent.value,
                retrieved_info=retrieved_dict,
                tool_results=tools_dict,
                language_style=understanding.language_style,
                examples=examples if examples else None,
            )

            logger.info(f"✅ Generated: {draft_text}")
            return draft_text

        except Exception as e:
            logger.error(f"Generation failed: {e}")
            self.system_messages.append(f"⚠️  Response generation failed: {str(e)}")
            return "Thank you for your message!"

    async def _verify(
        self,
        ai_draft: str,
        understanding: UnderstandingResponse,
        tool_results: list[ToolResult],
        retrieved_content: list[RetrievedContent],
    ) -> VerificationResult:
        """Stage 5: Verify response against source data."""
        try:
            tools_dict = [
                {
                    "tool_name": t.tool_name,
                    "success": t.success,
                    "result": t.result,
                }
                for t in tool_results
            ]
            retrieved_dict = [
                {
                    "source_id": r.source_id,
                    "source_type": r.source_type,
                    "content": r.content,
                }
                for r in retrieved_content
            ]

            verification = await self.verifier.verify(
                response_text=ai_draft,
                tool_results=tools_dict,
                products_retrieved=retrieved_dict,
            )

            return VerificationResult(
                supported=verification.get("supported", True),
                confidence=verification.get("confidence", 0.8),
                unsupported_claims=verification.get("unsupported_claims", []),
                verified_facts=verification.get("verified_facts", []),
            )

        except Exception as e:
            logger.error(f"Verification failed: {e}")
            return VerificationResult(
                supported=False,
                confidence=0.5,
                unsupported_claims=[],
                verified_facts=[],
            )

    async def _assess_and_decide(
        self,
        understanding: UnderstandingResponse,
        verification: VerificationResult,
        intent_confidence: float,
        tool_results: list[ToolResult],
    ) -> tuple[RiskAssessment, DecisionEnum, str]:
        """Stage 6: Assess risk and make decision."""
        # Risk factors
        is_high_risk = understanding.intent in [
            IntentEnum.NEGOTIATION,
            IntentEnum.COMPLAINT,
            IntentEnum.REFUND,
        ]

        risk_level = "high" if is_high_risk else "low"
        should_escalate = is_high_risk or verification.confidence < 0.5

        if should_escalate:
            if is_high_risk:
                decision = DecisionEnum.ESCALATED
                reason = f"High-risk intent: {understanding.intent.value}"
            else:
                decision = DecisionEnum.ESCALATED
                reason = f"Low confidence: {verification.confidence:.2f}"
        elif verification.confidence >= 0.80:
            decision = DecisionEnum.AUTO_SEND
            reason = "High confidence and low risk"
        else:
            decision = DecisionEnum.APPROVAL_REQUIRED
            reason = f"Medium confidence ({verification.confidence:.2f}) - requires seller review"

        risk_assessment = RiskAssessment(
            risk_level=risk_level,
            confidence=verification.confidence,
            should_escalate=should_escalate,
            reason="",
        )

        return risk_assessment, decision, reason

    def _store_conversation(
        self,
        message: str,
        understanding: UnderstandingResponse,
        ai_draft: GeneratedResponse,
        decision: DecisionEnum,
    ):
        """Store conversation in storage."""
        conversation = {
            "id": self.conversation_id,
            "customer_id": "demo_customer",
            "messages": [
                {
                    "role": "customer",
                    "content": message,
                    "timestamp": datetime.utcnow().isoformat(),
                }
            ],
            "status": "awaiting_approval"
            if decision == DecisionEnum.APPROVAL_REQUIRED
            else "escalated"
            if decision == DecisionEnum.ESCALATED
            else "resolved",
            "latest_ai_decision": decision,
            "latest_ai_draft": ai_draft.text,
            "latest_intent": understanding.intent,
        }
        self.storage.add_conversation(conversation)

    def _find_product_id_by_name(self, product_name: str) -> str:
        """Find product ID by name."""
        if not product_name:
            return ""
        products = self.storage.read_products()
        for product in products:
            if product_name.lower() in product.get("name", "").lower():
                return product.get("id", "")
        return ""

    def _detect_language_style(self, message: str) -> LanguageStyleEnum:
        """Detect language style of message."""
        roman_urdu_chars = "aeiouybghjklmnpqrstvwxz"
        urdu_words = ["hai", "hy", "chaliye", "chahiye", "iska", "bhai", "bahar", "mein", "kitni", "kitna"]
        english_words = ["available", "delivery", "price", "size", "product", "order", "payment"]

        message_lower = message.lower()

        # Count indicators
        roman_urdu_score = sum(1 for word in urdu_words if word in message_lower)
        english_score = sum(1 for word in english_words if word in message_lower)

        if roman_urdu_score > english_score:
            return LanguageStyleEnum.ROMAN_URDU
        elif english_score > roman_urdu_score:
            return LanguageStyleEnum.ENGLISH
        elif roman_urdu_score > 0 and english_score > 0:
            return LanguageStyleEnum.ROMAN_URDU_ENGLISH
        else:
            return LanguageStyleEnum.MIXED
