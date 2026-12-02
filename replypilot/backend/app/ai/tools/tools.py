"""Tool definitions for the agent."""

import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)


class Tool:
    """Base class for tools."""

    def __init__(self, name: str, description: str):
        """Initialize tool."""
        self.name = name
        self.description = description

    async def execute(self, **kwargs) -> Dict[str, Any]:
        """Execute the tool."""
        raise NotImplementedError


class StockCheckTool(Tool):
    """Check product stock availability."""

    def __init__(self, storage):
        """Initialize with storage."""
        super().__init__(
            name="get_stock",
            description="Check if a product is in stock in a specific size",
        )
        self.storage = storage

    async def execute(self, product_id: str, size: str) -> Dict[str, Any]:
        """Check stock for a product size."""
        try:
            product = self.storage.get_product(product_id)
            if not product:
                return {"success": False, "error": "Product not found"}

            stock = product.get("stock_by_size", {}).get(size, 0)
            return {
                "success": True,
                "product_id": product_id,
                "product_name": product.get("name"),
                "size": size,
                "stock": stock,
                "available": stock > 0,
            }
        except Exception as e:
            logger.error(f"Stock check failed: {e}")
            return {"success": False, "error": str(e)}


class PriceLookupTool(Tool):
    """Get product price."""

    def __init__(self, storage):
        """Initialize with storage."""
        super().__init__(name="get_price", description="Get the price of a product")
        self.storage = storage

    async def execute(self, product_id: str) -> Dict[str, Any]:
        """Get price for a product."""
        try:
            product = self.storage.get_product(product_id)
            if not product:
                return {"success": False, "error": "Product not found"}

            return {
                "success": True,
                "product_id": product_id,
                "product_name": product.get("name"),
                "price": product.get("price"),
            }
        except Exception as e:
            logger.error(f"Price lookup failed: {e}")
            return {"success": False, "error": str(e)}


class DeliveryFeeTool(Tool):
    """Calculate delivery fee for a city."""

    def __init__(self, storage):
        """Initialize with storage."""
        super().__init__(
            name="calculate_delivery_fee", description="Calculate delivery fee for a city"
        )
        self.storage = storage

    async def execute(self, city: str) -> Dict[str, Any]:
        """Calculate delivery fee."""
        try:
            if not city:
                return {"success": False, "error": "City not specified"}

            policies = self.storage.read_policies()
            for delivery in policies.get("delivery_cities", []):
                if delivery.get("city", "").lower() == city.lower():
                    return {
                        "success": True,
                        "city": city,
                        "delivery_fee": delivery.get("charge"),
                        "estimated_days": delivery.get("days"),
                    }

            return {"success": False, "error": f"No delivery info for {city}"}
        except Exception as e:
            logger.error(f"Delivery fee calculation failed: {e}")
            return {"success": False, "error": str(e)}


class CreateOrderTool(Tool):
    """Create an order."""

    def __init__(self, storage):
        """Initialize with storage."""
        super().__init__(name="create_order", description="Create a customer order")
        self.storage = storage

    async def execute(
        self,
        product_id: str,
        size: str,
        quantity: int,
        city: str,
        color: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Create an order."""
        try:
            product = self.storage.get_product(product_id)
            if not product:
                return {"success": False, "error": "Product not found"}

            # Calculate delivery fee
            delivery_fee = 0
            policies = self.storage.read_policies()
            for delivery in policies.get("delivery_cities", []):
                if delivery.get("city", "").lower() == city.lower():
                    delivery_fee = delivery.get("charge", 0)
                    break

            total = (product.get("price", 0) * quantity) + delivery_fee

            order = {
                "product_id": product_id,
                "product_name": product.get("name"),
                "size": size,
                "color": color,
                "quantity": quantity,
                "city": city,
                "delivery_fee": delivery_fee,
                "total": total,
                "status": "pending_confirmation",
            }

            created_order = self.storage.add_order(order)
            return {"success": True, "order": created_order}

        except Exception as e:
            logger.error(f"Order creation failed: {e}")
            return {"success": False, "error": str(e)}


class EscalateTool(Tool):
    """Escalate conversation to seller."""

    def __init__(self, storage):
        """Initialize with storage."""
        super().__init__(name="escalate", description="Escalate to seller review")
        self.storage = storage

    async def execute(self, conversation_id: str, reason: str) -> Dict[str, Any]:
        """Escalate conversation."""
        try:
            return {
                "success": True,
                "conversation_id": conversation_id,
                "reason": reason,
                "escalated": True,
            }
        except Exception as e:
            logger.error(f"Escalation failed: {e}")
            return {"success": False, "error": str(e)}
