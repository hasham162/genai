"""Product management API endpoints."""

from fastapi import APIRouter, HTTPException
from typing import List
from app.models.schemas import Product, CreateProductRequest, UpdateProductRequest
from app.storage import JsonStorage

router = APIRouter()
storage = JsonStorage("data")


@router.get("/products", response_model=List[Product])
async def list_products():
    """Get all products."""
    try:
        products = storage.read_products()
        return products
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/products/{product_id}", response_model=Product)
async def get_product(product_id: str):
    """Get a single product."""
    try:
        product = storage.get_product(product_id)
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        return product
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/products", response_model=Product)
async def create_product(request: CreateProductRequest):
    """Create a new product."""
    try:
        product = {
            "name": request.name,
            "category": request.category,
            "description": request.description,
            "price": request.price,
            "sizes": request.sizes,
            "colors": request.colors,
            "stock_by_size": request.stock_by_size,
            "stock_by_color": request.stock_by_color,
        }
        created = storage.add_product(product)
        return created
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/products/{product_id}", response_model=Product)
async def update_product(product_id: str, request: UpdateProductRequest):
    """Update a product."""
    try:
        updates = request.model_dump(exclude_unset=True)
        product = storage.update_product(product_id, updates)
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        return product
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/products/{product_id}")
async def delete_product(product_id: str):
    """Delete a product."""
    try:
        storage.delete_product(product_id)
        return {"success": True, "message": "Product deleted"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
