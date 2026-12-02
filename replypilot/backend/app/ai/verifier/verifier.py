"""Response verification module."""

import logging
import re
from typing import Dict, Any, List

from app.core.llm import get_llm_client

logger = logging.getLogger(__name__)


class ResponseVerifier:
    """Verify responses against source data."""

    def __init__(self, storage):
        """Initialize verifier."""
        self.storage = storage
        self.llm = get_llm_client()

    async def verify(
        self,
        response_text: str,
        tool_results: List[Dict[str, Any]],
        products_retrieved: List[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Verify response against source data.

        Check for:
        - Fabricated prices
        - Incorrect stock information
        - Wrong policies
        - Unsupported claims

        Returns:
            {
                "supported": bool,
                "confidence": float,
                "unsupported_claims": List[str],
                "verified_facts": List[str]
            }
        """
        unsupported_claims = []
        verified_facts = []
        confidence = 0.95

        try:
            # 1. Extract prices from response
            price_matches = re.findall(r"PKR\s*(\d+)", response_text)
            for price_str in price_matches:
                price = int(price_str)
                found = False

                # Check against tool results for PRODUCT PRICE
                for tool_result in tool_results:
                    if tool_result.get("success") and tool_result.get("tool_name") == "get_price":
                        tool_price = tool_result.get("result", {}).get("price")
                        if tool_price == price:
                            found = True
                            verified_facts.append(f"Price: PKR {price}")
                            break

                # Check against DELIVERY FEE if not found as product price
                if not found:
                    for tool_result in tool_results:
                        if tool_result.get("tool_name") == "calculate_delivery_fee" and tool_result.get("success"):
                            delivery_fee = tool_result.get("result", {}).get("fee")
                            if delivery_fee == price:
                                found = True
                                verified_facts.append(f"Delivery fee: PKR {price}")
                                break

                # If still not found, it's an unsupported claim
                if not found:
                    unsupported_claims.append(f"Price claim: PKR {price} (not verified in data)")
                    confidence -= 0.15

            # 2. Check stock/availability claims
            if "available" in response_text.lower() or "stock" in response_text.lower():
                for tool_result in tool_results:
                    if tool_result.get("tool_name") == "get_stock" and tool_result.get("success"):
                        stock = tool_result.get("result", {}).get("stock", 0)
                        if stock > 0:
                            verified_facts.append(f"Stock verified: {stock} available")
                        else:
                            unsupported_claims.append("Claimed item is available but it's out of stock")
                            confidence -= 0.2

            # 3. Check delivery information
            if "delivery" in response_text.lower():
                for tool_result in tool_results:
                    if tool_result.get("tool_name") == "calculate_delivery_fee" and tool_result.get("success"):
                        verified_facts.append(
                            f"Delivery verified for {tool_result.get('result', {}).get('city', 'city')}"
                        )

            # 4. Check payment method claims
            if "cod" in response_text.lower() or "cash" in response_text.lower():
                policies = self.storage.read_policies()
                payment_methods = policies.get("payment_methods", [])
                if any("COD" in method or "Cash" in method for method in payment_methods):
                    verified_facts.append("COD verified as available payment method")
                else:
                    unsupported_claims.append("COD is not an available payment method")
                    confidence -= 0.1

            # 5. Check for obviously wrong statements
            # (This is a simple heuristic)
            obviously_wrong = [
                "100% discount",
                "free delivery",
                "unlimited stock",
                "lifetime warranty",
            ]
            for wrong in obviously_wrong:
                if wrong.lower() in response_text.lower():
                    unsupported_claims.append(f"Unlikely claim: '{wrong}'")
                    confidence -= 0.15

            # Ensure confidence is in [0, 1]
            confidence = max(0.0, min(1.0, confidence))

            # If we have unsupported claims, regeneration might be needed
            supported = len(unsupported_claims) == 0

            return {
                "supported": supported,
                "confidence": confidence,
                "unsupported_claims": unsupported_claims,
                "verified_facts": verified_facts,
            }

        except Exception as e:
            logger.error(f"Verification failed: {e}")
            # Return conservative estimate
            return {
                "supported": False,
                "confidence": 0.5,
                "unsupported_claims": ["Verification error - manual review recommended"],
                "verified_facts": [],
            }

    async def regenerate_if_needed(
        self,
        original_response: str,
        verification: Dict[str, Any],
        tool_results: List[Dict[str, Any]],
        generator,
    ) -> tuple[str, Dict[str, Any]]:
        """
        Regenerate response if verification found issues.

        Returns:
            Tuple of (final_response, final_verification)
        """
        # If verification looks good, return as-is
        if verification["supported"] and verification["confidence"] >= 0.70:
            return original_response, verification

        # Try to fix by regenerating with corrected context
        logger.warning(
            f"Response verification failed. Regenerating. Issues: {verification['unsupported_claims']}"
        )

        # Create a note about what was wrong
        correction_note = f"""Previous response had issues:
{', '.join(verification['unsupported_claims'])}

Please regenerate the response based on verified tool results only."""

        try:
            # This would call generator with corrected context
            # For now, just return the original with lower confidence
            return original_response, {
                "supported": False,
                "confidence": max(0.3, verification["confidence"] - 0.2),
                "unsupported_claims": verification["unsupported_claims"],
                "verified_facts": verification["verified_facts"],
            }
        except Exception as e:
            logger.error(f"Regeneration failed: {e}")
            return original_response, verification
