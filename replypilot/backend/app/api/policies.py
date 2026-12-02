"""Store policies API endpoints."""

from fastapi import APIRouter, HTTPException
from app.models.schemas import PolicyDocument, UpdatePoliciesRequest
from app.storage import JsonStorage

router = APIRouter()
storage = JsonStorage("data")


@router.get("/policies", response_model=PolicyDocument)
async def get_policies():
    """Get store policies."""
    try:
        policies = storage.read_policies()
        return policies
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/policies", response_model=PolicyDocument)
async def update_policies(request: UpdatePoliciesRequest):
    """Update store policies."""
    try:
        updates = request.model_dump(exclude_unset=True)
        policies = storage.update_policies(updates)
        return policies
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
