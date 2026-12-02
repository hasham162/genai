"""Chat API endpoints."""

import logging
from fastapi import APIRouter, HTTPException
from app.models.schemas import ChatRequest, ChatResponse
from app.storage import JsonStorage
from app.services.pipeline import ChatPipeline

logger = logging.getLogger(__name__)
router = APIRouter()
storage = JsonStorage("data")


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Process a customer message through the full AI pipeline.
    
    Returns understanding, retrieval, tool results, generation,
    verification, and final decision.
    """
    try:
        logger.info(f"Processing message: {request.message}")
        pipeline = ChatPipeline(storage=storage)
        response = await pipeline.process_message(request.message)
        logger.info(f"Response decision: {response.decision}")
        return response
    except Exception as e:
        logger.error(f"Chat error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/chat/approve")
async def approve_response(conversation_id: str, response_text: str):
    """Seller approves the generated response."""
    try:
        conversation = storage.update_conversation(
            conversation_id,
            {
                "status": "resolved",
                "seller_response": response_text,
            },
        )
        return {"success": True, "conversation": conversation}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/chat/edit")
async def edit_response(conversation_id: str, edited_response: str):
    """Seller edits and sends the AI response."""
    try:
        conversation = storage.get_conversation(conversation_id)
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")

        # Store feedback
        feedback = {
            "conversation_id": conversation_id,
            "customer_message": conversation["messages"][-1]["content"],
            "ai_draft": conversation.get("latest_ai_draft", ""),
            "seller_response": edited_response,
            "intent": conversation.get("latest_intent", "other"),
            "correct": True,  # Seller edited means they found it helpful
        }
        storage.add_feedback(feedback)

        # Update conversation
        updated = storage.update_conversation(
            conversation_id,
            {
                "status": "resolved",
                "seller_response": edited_response,
            },
        )

        return {"success": True, "conversation": updated, "feedback": feedback}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/chat/escalate")
async def escalate_response(conversation_id: str, reason: str = ""):
    """Escalate conversation to seller review."""
    try:
        conversation = storage.update_conversation(
            conversation_id,
            {
                "status": "escalated",
                "escalation_reason": reason,
            },
        )
        return {"success": True, "conversation": conversation}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
