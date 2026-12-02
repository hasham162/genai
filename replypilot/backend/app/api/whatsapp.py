"""WhatsApp integration API endpoints."""

import logging
from typing import Optional
from fastapi import APIRouter, Request, HTTPException, Query
from pydantic import BaseModel
from app.integrations.whatsapp_client import WhatsAppClient
from app.integrations.whatsapp_webhook import WhatsAppWebhookHandler, WhatsAppWebhookMessage
from app.services.pipeline import ChatPipeline
from app.storage import JsonStorage
from app.core.config import Settings

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/whatsapp", tags=["whatsapp"])

settings = Settings()
storage = JsonStorage()

# Initialize WhatsApp client
whatsapp_client = WhatsAppClient(
    api_key=settings.whatsapp_api_key,
    phone_number_id=settings.whatsapp_phone_number_id,
    business_account_id=settings.whatsapp_business_account_id
)


class WhatsAppMessageRequest(BaseModel):
    """Request to send a WhatsApp message."""
    
    recipient_phone: str
    message_text: str


class WhatsAppWebhookVerification(BaseModel):
    """Webhook verification payload."""
    
    hub_mode: str
    hub_challenge: str
    hub_verify_token: str


@router.get("/webhook")
async def verify_webhook(
    hub_mode: Optional[str] = Query(None, alias="hub.mode"),
    hub_challenge: Optional[str] = Query(None, alias="hub.challenge"),
    hub_verify_token: Optional[str] = Query(None, alias="hub.verify_token")
) -> dict:
    """Verify WhatsApp webhook (GET request from Meta).
    
    This endpoint handles the initial webhook verification challenge from Meta.
    Required for setting up WhatsApp webhook in Meta Business Manager.
    
    Args:
        hub_mode: Should be "subscribe"
        hub_challenge: Challenge string to echo back
        hub_verify_token: Token for verification
        
    Returns:
        Challenge value if verification successful
    """
    try:
        # Handle both underscore and dot notation from Meta
        mode = hub_mode
        challenge = hub_challenge
        verify_token = hub_verify_token
        
        logger.info(f"Webhook verification attempt with mode={mode}")
        
        # Verify parameters are present
        if not mode or not challenge or not verify_token:
            logger.warning("Missing webhook verification parameters")
            raise HTTPException(status_code=400, detail="Missing required parameters")
        
        # Verify the token matches
        if not whatsapp_client.validate_webhook_token(verify_token, settings.whatsapp_webhook_verify_token):
            logger.warning(f"Invalid webhook verification token: {verify_token}")
            raise HTTPException(status_code=403, detail="Invalid verification token")
        
        # Verify mode is subscribe
        if mode != "subscribe":
            raise HTTPException(status_code=400, detail="Invalid hub mode")
        
        logger.info("Webhook verified successfully")
        return {"hub_challenge": challenge}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Webhook verification failed: {e}")
        raise HTTPException(status_code=500, detail="Webhook verification failed")


@router.post("/webhook")
async def receive_webhook(request: Request) -> dict:
    """Receive incoming WhatsApp messages via webhook.
    
    This endpoint receives all WhatsApp events (messages, status updates, errors).
    It processes incoming messages through the ReplyPilot pipeline and sends responses.
    
    Returns:
        Acknowledgment of receipt
    """
    try:
        payload = await request.json()
        logger.info(f"Received WhatsApp webhook: {payload}")
        
        # Determine event type
        event_type = WhatsAppWebhookHandler.determine_event_type(payload)
        logger.info(f"Event type: {event_type}")
        
        if event_type == "message":
            # Handle incoming message
            webhook_message = WhatsAppWebhookHandler.parse_webhook_payload(payload)
            if webhook_message:
                await _handle_incoming_message(webhook_message)
                
        elif event_type == "status":
            # Handle message status update
            status_update = WhatsAppWebhookHandler.parse_webhook_status(payload)
            if status_update:
                logger.info(f"Message status update: {status_update.message_id} -> {status_update.status}")
                # Could store status in database here
                
        elif event_type == "error":
            # Handle error
            error = WhatsAppWebhookHandler.parse_webhook_error(payload)
            logger.error(f"WhatsApp error: {error}")
        
        # Always return 200 OK to acknowledge receipt
        return {"status": "ok"}
        
    except Exception as e:
        logger.error(f"Error processing webhook: {e}")
        # Still return 200 to prevent WhatsApp from retrying
        return {"status": "ok", "error": str(e)}


async def _handle_incoming_message(webhook_message: WhatsAppWebhookMessage) -> None:
    """Process incoming WhatsApp message through pipeline.
    
    Args:
        webhook_message: Parsed WhatsApp message
    """
    try:
        logger.info(f"Processing WhatsApp message from {webhook_message.from_phone}")
        
        # Run the message through the ReplyPilot pipeline
        pipeline = ChatPipeline()
        chat_response = await pipeline.process_message(
            message=webhook_message.message_text,
            user_id=webhook_message.from_phone,
            source="whatsapp"
        )
        
        # Store the conversation
        storage.add_conversation(
            customer_id=webhook_message.from_phone,
            message=webhook_message.message_text,
            response=chat_response,
            source="whatsapp"
        )
        
        # Determine if we should auto-send or require approval
        should_auto_send = chat_response.decision == "auto_send"
        
        if should_auto_send:
            # Auto-send the response
            result = await whatsapp_client.send_message(
                recipient_phone=webhook_message.from_phone,
                message_text=chat_response.ai_draft
            )
            
            if result["success"]:
                logger.info(f"Auto-sent response to {webhook_message.from_phone}")
                storage.update_conversation(
                    conversation_id=chat_response.conversation_id,
                    status="auto_sent",
                    whatsapp_message_id=result.get("message_id")
                )
            else:
                logger.error(f"Failed to send WhatsApp message: {result}")
                storage.update_conversation(
                    conversation_id=chat_response.conversation_id,
                    status="send_failed"
                )
        else:
            # Require seller approval - send to seller via dashboard or separate notification
            logger.info(f"Response needs approval for {webhook_message.from_phone}: {chat_response.decision}")
            storage.update_conversation(
                conversation_id=chat_response.conversation_id,
                status="pending_approval"
            )
            
            # Optional: Send seller a notification
            # This could be via email, dashboard notification, etc.
            await _notify_seller_pending_approval(chat_response, webhook_message)
            
    except Exception as e:
        logger.error(f"Error handling incoming WhatsApp message: {e}")


async def _notify_seller_pending_approval(chat_response, webhook_message) -> None:
    """Notify seller that a response needs approval.
    
    Args:
        chat_response: The AI-generated response
        webhook_message: The incoming message
    """
    try:
        # Could send email, dashboard notification, etc.
        logger.info(f"Seller notification needed for conversation {chat_response.conversation_id}")
        # Implementation depends on your notification system
    except Exception as e:
        logger.error(f"Error notifying seller: {e}")


@router.post("/send")
async def send_message(request: WhatsAppMessageRequest) -> dict:
    """Send a WhatsApp message directly (for testing).
    
    Args:
        request: Contains recipient phone and message text
        
    Returns:
        Result of sending the message
    """
    try:
        if not request.recipient_phone or not request.message_text:
            raise HTTPException(status_code=400, detail="Missing recipient_phone or message_text")
        
        result = await whatsapp_client.send_message(
            recipient_phone=request.recipient_phone,
            message_text=request.message_text
        )
        
        return result
        
    except Exception as e:
        logger.error(f"Error sending WhatsApp message: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to send message: {str(e)}")


@router.get("/status/{message_id}")
async def get_message_status(message_id: str) -> dict:
    """Get the status of a sent WhatsApp message.
    
    Args:
        message_id: WhatsApp message ID
        
    Returns:
        Message status
    """
    try:
        # This would query your storage for message status
        # Implementation depends on your database schema
        return {
            "message_id": message_id,
            "status": "unknown",
            "note": "Status tracking requires database integration"
        }
    except Exception as e:
        logger.error(f"Error getting message status: {e}")
        raise HTTPException(status_code=500, detail="Failed to get status")


@router.get("/health")
async def whatsapp_health() -> dict:
    """Check WhatsApp integration health.
    
    Returns:
        Health status of WhatsApp integration
    """
    try:
        # Debug logging
        logger.info(f"Health check - API key: {settings.whatsapp_api_key[:20]}...")
        logger.info(f"Health check - Phone ID: {settings.whatsapp_phone_number_id}")
        
        # Check if credentials are configured
        api_key_configured = bool(settings.whatsapp_api_key and settings.whatsapp_api_key != "your-whatsapp-api-key-here")
        phone_id_configured = bool(settings.whatsapp_phone_number_id and settings.whatsapp_phone_number_id != "your-phone-number-id-here")
        
        logger.info(f"API key configured: {api_key_configured}, Phone ID configured: {phone_id_configured}")
        
        return {
            "status": "healthy" if api_key_configured and phone_id_configured else "unconfigured",
            "api_key_configured": api_key_configured,
            "phone_number_id_configured": phone_id_configured,
            "message": "WhatsApp integration ready" if api_key_configured and phone_id_configured else "Missing API credentials. Add to .env file."
        }
    except Exception as e:
        logger.error(f"Error checking WhatsApp health: {e}")
        return {
            "status": "error",
            "error": str(e)
        }
