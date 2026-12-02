"""WhatsApp webhook handler for processing incoming messages."""

import logging
import json
from typing import Optional
from pydantic import BaseModel

logger = logging.getLogger(__name__)


class WhatsAppWebhookStatus(BaseModel):
    """WhatsApp message status update."""
    
    message_id: str
    status: str  # sent, delivered, read, failed
    timestamp: str
    recipient_id: str


class WhatsAppWebhookMessage(BaseModel):
    """Incoming WhatsApp message from webhook."""
    
    message_id: str
    from_phone: str
    from_name: Optional[str]
    message_text: str
    message_type: str  # text, image, document, etc.
    timestamp: str


class WhatsAppWebhookHandler:
    """Handles incoming WhatsApp webhook events."""

    @staticmethod
    def parse_webhook_payload(payload: dict) -> Optional[WhatsAppWebhookMessage]:
        """Parse incoming webhook payload and extract message.
        
        Args:
            payload: Raw webhook payload from WhatsApp
            
        Returns:
            WhatsAppWebhookMessage if valid message, None otherwise
        """
        try:
            # WhatsApp webhook structure:
            # {
            #   "object": "whatsapp_business_account",
            #   "entry": [{
            #     "id": "...",
            #     "changes": [{
            #       "value": {
            #         "messaging_product": "whatsapp",
            #         "messages": [{
            #           "from": "1234567890",
            #           "id": "wamid.xxx",
            #           "timestamp": "1234567890",
            #           "type": "text",
            #           "text": {
            #             "body": "message content"
            #           }
            #         }],
            #         "contacts": [{
            #           "profile": {"name": "Name"},
            #           "wa_id": "1234567890"
            #         }]
            #       }
            #     }]
            #   }]
            # }
            
            if "entry" not in payload or not payload["entry"]:
                return None
            
            entry = payload["entry"][0]
            if "changes" not in entry or not entry["changes"]:
                return None
            
            changes = entry["changes"][0]
            if "value" not in changes:
                return None
            
            value = changes["value"]
            
            # Check if this is a message event
            if "messages" not in value or not value["messages"]:
                return None
            
            message = value["messages"][0]
            
            # Extract message details
            message_id = message.get("id")
            from_phone = message.get("from")
            message_type = message.get("type", "text")
            timestamp = message.get("timestamp")
            
            # Extract message content based on type
            message_text = ""
            if message_type == "text":
                message_text = message.get("text", {}).get("body", "")
            elif message_type == "image":
                message_text = "[Image received]"
            elif message_type == "document":
                message_text = "[Document received]"
            elif message_type == "audio":
                message_text = "[Audio received]"
            elif message_type == "video":
                message_text = "[Video received]"
            else:
                message_text = f"[{message_type.upper()} received]"
            
            # Extract contact name
            from_name = None
            if "contacts" in value and value["contacts"]:
                contact = value["contacts"][0]
                from_name = contact.get("profile", {}).get("name")
            
            # Create normalized message object
            webhook_message = WhatsAppWebhookMessage(
                message_id=message_id,
                from_phone=from_phone,
                from_name=from_name,
                message_text=message_text,
                message_type=message_type,
                timestamp=timestamp
            )
            
            logger.info(f"Parsed WhatsApp message from {from_phone}: {message_text[:50]}")
            return webhook_message
            
        except Exception as e:
            logger.error(f"Error parsing webhook payload: {e}")
            return None

    @staticmethod
    def parse_webhook_status(payload: dict) -> Optional[WhatsAppWebhookStatus]:
        """Parse webhook payload for message status update.
        
        Args:
            payload: Raw webhook payload from WhatsApp
            
        Returns:
            WhatsAppWebhookStatus if valid status update, None otherwise
        """
        try:
            if "entry" not in payload or not payload["entry"]:
                return None
            
            entry = payload["entry"][0]
            if "changes" not in entry or not entry["changes"]:
                return None
            
            changes = entry["changes"][0]
            if "value" not in changes:
                return None
            
            value = changes["value"]
            
            # Check if this is a status update event
            if "statuses" not in value or not value["statuses"]:
                return None
            
            status_obj = value["statuses"][0]
            
            status_update = WhatsAppWebhookStatus(
                message_id=status_obj.get("id"),
                status=status_obj.get("status"),  # sent, delivered, read, failed
                timestamp=status_obj.get("timestamp"),
                recipient_id=status_obj.get("recipient_id")
            )
            
            logger.info(f"Message {status_update.message_id} status: {status_update.status}")
            return status_update
            
        except Exception as e:
            logger.error(f"Error parsing status webhook: {e}")
            return None

    @staticmethod
    def parse_webhook_error(payload: dict) -> Optional[dict]:
        """Parse webhook payload for error events.
        
        Args:
            payload: Raw webhook payload from WhatsApp
            
        Returns:
            Error details if present, None otherwise
        """
        try:
            if "entry" not in payload or not payload["entry"]:
                return None
            
            entry = payload["entry"][0]
            if "changes" not in entry or not entry["changes"]:
                return None
            
            changes = entry["changes"][0]
            if "value" not in changes:
                return None
            
            value = changes["value"]
            
            # Check if this is an error event
            if "errors" not in value or not value["errors"]:
                return None
            
            error = value["errors"][0]
            logger.error(f"WhatsApp webhook error: {error}")
            return error
            
        except Exception as e:
            logger.error(f"Error parsing error webhook: {e}")
            return None

    @staticmethod
    def determine_event_type(payload: dict) -> str:
        """Determine the type of webhook event.
        
        Args:
            payload: Raw webhook payload
            
        Returns:
            Event type: "message", "status", "error", or "unknown"
        """
        try:
            if "entry" not in payload or not payload["entry"]:
                return "unknown"
            
            entry = payload["entry"][0]
            if "changes" not in entry or not entry["changes"]:
                return "unknown"
            
            value = entry["changes"][0].get("value", {})
            
            if "messages" in value:
                return "message"
            elif "statuses" in value:
                return "status"
            elif "errors" in value:
                return "error"
            else:
                return "unknown"
                
        except Exception as e:
            logger.error(f"Error determining event type: {e}")
            return "unknown"
