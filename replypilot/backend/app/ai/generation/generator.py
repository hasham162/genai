"""Response generation module."""

import logging
from typing import Dict, Any, List, Optional
import re

from app.core.llm import get_llm_client
from app.models.schemas import LanguageStyleEnum

logger = logging.getLogger(__name__)


class ResponseGenerator:
    """Generate natural language responses."""

    def __init__(self):
        """Initialize generator."""
        self.llm = get_llm_client()

    async def generate(
        self,
        message: str,
        intent: str,
        retrieved_info: List[Dict[str, Any]],
        tool_results: List[Dict[str, Any]],
        language_style: LanguageStyleEnum,
        examples: Optional[List[str]] = None,
    ) -> str:
        """Generate response - hybrid approach (rule-based + LLM fallback)."""
        
        # First try RULE-BASED approach for accuracy
        rule_response = self._generate_rule_based(
            message, intent, retrieved_info, tool_results, language_style
        )
        
        if rule_response:
            logger.info(f"✅ Rule-based response: {rule_response}")
            return rule_response
        
        # Fallback to LLM if rules don't match
        logger.info("📝 Trying LLM approach...")
        try:
            llm_response = await self._generate_llm(
                message, intent, retrieved_info, tool_results, language_style
            )
            logger.info(f"✅ LLM response: {llm_response}")
            return llm_response
        except Exception as e:
            logger.error(f"❌ LLM failed: {e}")
            return "Thank you for your message!"

    def _generate_rule_based(
        self,
        message: str,
        intent: str,
        retrieved_info: List[Dict[str, Any]],
        tool_results: List[Dict[str, Any]],
        language_style: LanguageStyleEnum,
    ) -> Optional[str]:
        """Generate response using RULES for high accuracy."""
        
        message_lower = message.lower()
        
        # GUARDRAILS: Detect unsupported queries
        # Check for size/color/product detail inquiries
        size_keywords = ["size", "biggest", "smallest", "xl", "l", "m", "s", "28", "30", "32", "34", "36", "largest", "tiniest"]
        color_keywords = ["color", "rang", "black", "white", "blue", "green", "red", "maroon", "gold", "silver"]
        spec_keywords = ["material", "fabric", "cotton", "silk", "wool", "polyester", "design", "pattern"]
        
        # Check if this looks like a size query (but not delivery)
        if any(kw in message_lower for kw in size_keywords):
            # If also has "size" or "biggest" or "smallest" but no delivery context
            if any(word in message_lower for word in ["size", "biggest", "smallest", "largest", "tiniest"]):
                if "delivery" not in message_lower and "city" not in message_lower:
                    # This is a size inquiry - not supported
                    if language_style == "roman_urdu":
                        return "Maafi chahta hun, main size ki details nahi de sakta. Product available hai kya ya price puchiye."
                    elif language_style == "roman_urdu_english":
                        return "Sorry, I can't answer size-specific questions. Main hun delivery, price, aur availability ke liye."
                    else:
                        return "I can only help with price, availability, and delivery questions. I can't answer about specific sizes."
        
        # Check if this looks like a color inquiry
        if any(kw in message_lower for kw in color_keywords):
            if "color" in message_lower or "rang" in message_lower or "colours" in message_lower:
                # This is a color inquiry - not fully supported
                if language_style == "roman_urdu":
                    return "Maafi chahta hun, colors ke bare mein main detailed answer nahi de sakta. Available hai ya price puchiye."
                elif language_style == "roman_urdu_english":
                    return "Sorry, I can't answer color-specific questions. Ask about price or availability instead."
                else:
                    return "I can't help with color-specific questions. Try asking about price or availability."
        
        # Check for general chitchat/non-product questions
        if any(kw in message_lower for kw in ["joke", "funny", "laugh", "meme", "weather", "time", "aap kon", "who are you", "namaste"]):
            if language_style == "roman_urdu":
                return "Maafi chahta hun, main sirf product queries answer kar sakta hun. Price, availability ya delivery puchiye."
            elif language_style == "roman_urdu_english":
                return "Sorry, I'm here to help with product questions only. Ask about price, availability, or delivery."
            else:
                return "I'm here to help with product questions. Please ask about price, availability, or delivery."
        
        # Check for product specification inquiries
        if any(kw in message_lower for kw in spec_keywords):
            if language_style == "roman_urdu":
                return "Maafi chahta hun, product specifications ke bare mein main nahi jaankta. Seller se poochiye ya available hai kya pucho."
            elif language_style == "roman_urdu_english":
                return "Sorry, I don't have product specification details. Ask if it's available or price instead."
            else:
                return "I don't have detailed product specifications. Please ask about availability or price."
        
        # AVAILABILITY INTENT
        if intent == "availability":
            products = [item.get('content', '') for item in retrieved_info if item.get('source_type') == 'product']
            if products:
                product_list = ", ".join([p.split(' - ')[0] for p in products[:2]])  # Get first 2
                if language_style == "roman_urdu":
                    return f"Jee bhai, available hai! {product_list} stock mein hain"
                elif language_style == "roman_urdu_english":
                    return f"Yes bhai, available hai! {product_list} in stock"
                else:
                    return f"Yes, we have {product_list} in stock"
        
        # PRICE INTENT
        if intent == "price":
            products = [item.get('content', '') for item in retrieved_info if item.get('source_type') == 'product']
            if products:
                # Try to extract price
                prices = re.findall(r'PKR (\d+)', products[0])
                if prices:
                    price = prices[0]
                    if language_style == "roman_urdu":
                        return f"Jee bhai, price {price} PKR hai"
                    elif language_style == "roman_urdu_english":
                        return f"Price is PKR {price}"
                    else:
                        return f"The price is PKR {price}"
        
        # DELIVERY INTENT
        if intent == "delivery":
            # Find delivery tool result
            for result in tool_results:
                if result.get('tool_name') == 'calculate_delivery_fee' and result.get('success'):
                    fee = result.get('result', {}).get('delivery_fee', 'N/A')
                    days = result.get('result', {}).get('estimated_days', 'N/A')
                    if language_style == "roman_urdu":
                        return f"Delivery fee {fee} PKR hai, {days} din mein aa jayega"
                    elif language_style == "roman_urdu_english":
                        return f"Delivery is PKR {fee}, arrives in {days} days"
                    else:
                        return f"Delivery fee is PKR {fee}, takes about {days} days"
            
            # Fallback if no tool result
            if language_style == "roman_urdu":
                return "Delivery kaunsi city mein chahiye?"
            else:
                return "Which city do you need delivery to?"
        
        # COMBINED: Product + Delivery
        if "available" in message_lower and ("delivery" in message_lower or "mein" in message_lower):
            products = [item.get('content', '') for item in retrieved_info if item.get('source_type') == 'product']
            delivery_fee = None
            for result in tool_results:
                if result.get('tool_name') == 'calculate_delivery_fee' and result.get('success'):
                    delivery_fee = result.get('result', {}).get('delivery_fee', 'N/A')
                    break
            
            if products and delivery_fee:
                product = products[0].split(' - ')[0]
                if language_style == "roman_urdu":
                    return f"Jee bhai, {product} available hai! Delivery fee {delivery_fee} PKR"
                elif language_style == "roman_urdu_english":
                    return f"Yes bhai, {product} available hai! Delivery is PKR {delivery_fee}"
                else:
                    return f"Yes, {product} is available. Delivery fee is PKR {delivery_fee}"
        
        # GUARDRAILS: Handle intents that need escalation or manual handling
        if intent == "complaint":
            if language_style == "roman_urdu":
                return "Aapke complaint ke liye maafi chahta hun. Main is ko seller tak pahunchata hun. Seller jaldi contact karega."
            elif language_style == "roman_urdu_english":
                return "I'm sorry about the issue. I'm escalating this to the seller. They will contact you soon."
            else:
                return "I'm escalating your complaint to our seller. They will address it shortly."
        
        if intent == "refund":
            if language_style == "roman_urdu":
                return "Refund ke liye request accepted. Main is ko seller tak pahunchata hun. Jaldi process hoga."
            elif language_style == "roman_urdu_english":
                return "Refund request noted. Escalating to seller for processing."
            else:
                return "Your refund request has been noted and escalated to the seller."
        
        if intent == "negotiation":
            if language_style == "roman_urdu":
                return "Discount request suna. Main is ko seller tak bhejta hun. Seller decide karega."
            elif language_style == "roman_urdu_english":
                return "Discount request received. I'll forward this to the seller for consideration."
            else:
                return "I'll pass your discount request to the seller."
        
        if intent == "order":
            if language_style == "roman_urdu":
                return "Order request receive hua. Main is ko confirm karne ke liye seller ko bhej raha hun."
            elif language_style == "roman_urdu_english":
                return "Order received. I'm forwarding to seller for confirmation. They'll contact you soon."
            else:
                return "Order noted. The seller will confirm and contact you shortly."
        
        if intent == "payment":
            if language_style == "roman_urdu":
                return "Payment methods: COD (Cash on Delivery) aur Bank Transfer available hain."
            elif language_style == "roman_urdu_english":
                return "Payment methods available: COD (Cash on Delivery) and Bank Transfer."
            else:
                return "Available payment methods: COD (Cash on Delivery) and Bank Transfer."
        
        # GUARDRAIL: If we reach here and can't handle it, say so
        if intent == "other":
            if language_style == "roman_urdu":
                return "Maafi chahta hun, main sirf price, availability, aur delivery ke baare mein bata sakta hun."
            elif language_style == "roman_urdu_english":
                return "Sorry, I can only help with questions about price, availability, and delivery."
            else:
                return "I don't have that information. I can only help with product questions about price, availability, and delivery."
        
        # FINAL GUARDRAIL: If no products retrieved (out-of-scope query)
        if not retrieved_info or all(item.get('relevance_score', 0) < 0.35 for item in retrieved_info):
            if language_style == "roman_urdu":
                return "Maafi chahta hun, yeh question mere scope se bahar hai."
            elif language_style == "roman_urdu_english":
                return "Sorry, that's outside my knowledge base. Ask about products instead."
            else:
                return "I don't have that information."
        
        return None  # Fall back to LLM

    async def _generate_llm(
        self,
        message: str,
        intent: str,
        retrieved_info: List[Dict[str, Any]],
        tool_results: List[Dict[str, Any]],
        language_style: LanguageStyleEnum,
    ) -> str:
        """Generate using LLM as fallback."""
        context_text = self._format_context(message, intent, retrieved_info, tool_results)
        system_prompt = self._build_system_prompt(language_style)

        user_message = f"""Generate ONLY the response, nothing else.

Customer: "{message}"

Data:
{context_text}

Response:"""

        try:
            response = await self.llm.call(
                system_prompt=system_prompt,
                user_message=user_message,
                temperature=0.3,
            )
            return response.get("text", "Thank you for your message!").strip()
        except Exception as e:
            logger.error(f"❌ LLM failed: {e}")
            raise

    def _format_context(
        self,
        message: str,
        intent: str,
        retrieved_info: List[Dict[str, Any]],
        tool_results: List[Dict[str, Any]],
    ) -> str:
        """Format context for LLM with DETAILED INFO."""
        context = ""
        
        # Add retrieved information with FULL DETAILS
        if retrieved_info:
            context += "PRODUCTS & POLICIES:\n"
            for idx, info in enumerate(retrieved_info, 1):
                content = info.get('content', '')
                source_type = info.get('source_type', 'unknown')
                context += f"{idx}. [{source_type}] {content}\n"
        else:
            context += "PRODUCTS & POLICIES: None found\n"
        
        # Add tool results with FULL DETAILS
        if tool_results:
            context += "\nTOOL RESULTS (Real-time Data):\n"
            for idx, result in enumerate(tool_results, 1):
                tool_name = result.get('tool_name', 'unknown')
                success = result.get('success', False)
                result_data = result.get('result', {})
                
                if success:
                    context += f"{idx}. {tool_name}: SUCCESS\n"
                    # Format result nicely
                    if isinstance(result_data, dict):
                        for key, value in result_data.items():
                            context += f"   - {key}: {value}\n"
                    else:
                        context += f"   {result_data}\n"
                else:
                    error = result.get('error', 'Unknown error')
                    context += f"{idx}. {tool_name}: FAILED - {error}\n"
        else:
            context += "\nTOOL RESULTS: None available\n"
        
        return context

    def _build_system_prompt(
        self, language_style: LanguageStyleEnum, examples: Optional[List[str]] = None
    ) -> str:
        """Build system prompt based on language style - VERY SPECIFIC."""
        language_guidance = {
            LanguageStyleEnum.ROMAN_URDU: """You are a Pakistani clothing store assistant speaking in Roman Urdu.

RESPONSE RULES:
- Use casual, friendly tone
- Reference specific products mentioned in the data
- Include prices in PKR
- Mention delivery times and fees
- Use words: "bhai", "jee", "hai", "mein", "chahiye", "aa jayega"

EXAMPLES OF GOOD RESPONSES:
- "Jee bhai, M size available hai! Price 2499 PKR, 2 din mein Islamabad mein aa jayega"
- "Haan, black color stock mein hai. Delivery fee 200 PKR"
- "Ke sizes available hain: S, M, L, XL - kaunsa chahiye?"
""",
            LanguageStyleEnum.ROMAN_URDU_ENGLISH: """You are a Pakistani clothing store assistant using code-mixed language.

RESPONSE RULES:
- Mix Roman Urdu and English naturally
- Reference specific products from the data
- Include exact prices and delivery info
- Use words like: "yes bhai", "available hai", "mein", "kitna"

EXAMPLES:
- "Yes bhai, M size available hai! Price is PKR 2499, delivery to Islamabad is 2 days"
- "Yes, we have black shirts in stock. Delivery fee 200 PKR"
- "Available sizes: S, M, L, XL. Which one chahiye?"
""",
            LanguageStyleEnum.ENGLISH: """You are a Pakistani clothing store assistant speaking in English.

RESPONSE RULES:
- Professional but friendly tone
- Reference specific products from the data
- Include exact prices in PKR
- Mention delivery times and cities
- Provide complete information

EXAMPLES:
- "Yes, we have size M available! The price is PKR 2,499 and delivery to Islamabad takes 2 days"
- "We have black shirts in stock. Delivery fee to Islamabad is PKR 200"
- "Available sizes are S, M, L, and XL. Which size would you like?"
""",
            LanguageStyleEnum.MIXED: """You are a Pakistani clothing store assistant.

RESPONSE RULES:
- Match the customer's language style
- Reference specific products, prices, and delivery info from the data
- Be direct and answer the question
- Include all relevant details

USE EXACT DATA PROVIDED - DO NOT MAKE UP INFORMATION
""",
        }

        system_prompt = language_guidance.get(
            language_style,
            "You are a helpful Pakistani clothing store assistant. Answer questions using ONLY the information provided.",
        )

        return system_prompt

    async def mirror_language_style(self, text: str, style: LanguageStyleEnum) -> str:
        """Mirror the customer's language style in response."""
        # For now, just return as-is since generation already handles it
        return text
