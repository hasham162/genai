"""Conversation management API endpoints."""

from fastapi import APIRouter, HTTPException
from typing import List
from app.models.schemas import Conversation, DashboardMetrics
from app.storage import JsonStorage

router = APIRouter()
storage = JsonStorage("data")


@router.get("/conversations", response_model=List[Conversation])
async def list_conversations():
    """Get all conversations."""
    try:
        conversations = storage.read_conversations()
        return conversations
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/conversations/{conversation_id}", response_model=Conversation)
async def get_conversation(conversation_id: str):
    """Get a single conversation."""
    try:
        conversation = storage.get_conversation(conversation_id)
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
        return conversation
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/conversations/status/{status}", response_model=List[Conversation])
async def get_conversations_by_status(status: str):
    """Get conversations by status."""
    try:
        conversations = storage.search_conversations_by_status(status)
        return conversations
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/dashboard/metrics", response_model=DashboardMetrics)
async def get_dashboard_metrics():
    """Get dashboard metrics."""
    try:
        metrics = storage.get_dashboard_metrics()
        return {
            **metrics,
            "recent_activity": [],  # TODO: Implement recent activity
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
