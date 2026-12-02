"""Order management API endpoints."""

from fastapi import APIRouter, HTTPException
from typing import List
from app.models.schemas import Order, CreateOrderRequest
from app.storage import JsonStorage

router = APIRouter()
storage = JsonStorage("data")


@router.get("/orders", response_model=List[Order])
async def list_orders():
    """Get all orders."""
    try:
        orders = storage.read_orders()
        return orders
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/orders/{order_id}", response_model=Order)
async def get_order(order_id: str):
    """Get a single order."""
    try:
        order = storage.get_order(order_id)
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")
        return order
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/orders", response_model=Order)
async def create_order(request: CreateOrderRequest):
    """Create a new order from AI pipeline."""
    try:
        # Get product and pricing info
        product = storage.get_product(request.product_id)
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")

        # Calculate delivery fee
        policies = storage.read_policies()
        delivery_fee = 0.0
        for delivery in policies.get("delivery_cities", []):
            if delivery.get("city").lower() == request.city.lower():
                delivery_fee = delivery.get("charge", 0.0)
                break

        # Create order
        order = {
            "product_id": request.product_id,
            "product_name": product.get("name", ""),
            "size": request.size,
            "color": request.color,
            "quantity": request.quantity,
            "city": request.city,
            "delivery_fee": delivery_fee,
            "total": (product.get("price", 0.0) * request.quantity) + delivery_fee,
            "status": "pending_confirmation",
        }
        created = storage.add_order(order)
        return created
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/orders/{order_id}/status")
async def update_order_status(order_id: str, status: str):
    """Update order status."""
    try:
        order = storage.update_order(order_id, {"status": status})
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")
        return {"success": True, "order": order}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
