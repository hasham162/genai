"""WhatsApp Business API client."""

import logging
import httpx
from typing import Optional
from pydantic import BaseModel
from app.models.schemas import ChatResponse

logger = logging.getLogger(__name__)


class WhatsAppMessage(BaseModel):
    """WhatsApp message model."""
    
    recipient_phone_number: str  # e.g., "+923001234567"
    message_text: str
    message_type: str = "text"  # text, image, document, etc.


class WhatsAppWebhookMessage(BaseModel):
    """Incoming WhatsApp webhook message."""
    
    from_phone: str
    from_name: str
    message_id: str
    message_text: str
    timestamp: str


class WhatsAppClient:
    """WhatsApp Business API client for sending and receiving messages."""

    def __init__(
        self,
        api_key: str,
        phone_number_id: str,
        business_account_id: str,
        api_version: str = "v18.0"
    ):
        """Initialize WhatsApp client.
        
        Args:
            api_key: WhatsApp Business API access token
            phone_number_id: Phone number ID from Meta Business Manager
            business_account_id: Business account ID from Meta Business Manager
            api_version: WhatsApp API version (default v18.0)
        """
        self.api_key = api_key
        self.phone_number_id = phone_number_id
        self.business_account_id = business_account_id
        self.api_version = api_version
        self.base_url = f"https://graph.instagram.com/{api_version}"
        self.messages_url = f"{self.base_url}/{phone_number_id}/messages"
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }

    async def send_message(
        self,
        recipient_phone: str,
        message_text: str,
        message_type: str = "text"
    ) -> dict:
        """Send a text message via WhatsApp.
        
        Args:
            recipient_phone: Recipient phone number (with country code, e.g., "+923001234567")
            message_text: Message body
            message_type: Type of message (default: "text")
            
        Returns:
            Response from WhatsApp API
        """
        payload = {
            "messaging_product": "whatsapp",
            "to": recipient_phone,
            "type": message_type,
            "text": {
                "preview_url": False,
                "body": message_text
            }
        }
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.messages_url,
                    json=payload,
                    headers=self.headers,
                    timeout=30.0
                )
                
                if response.status_code in [200, 201]:
                    logger.info(f"WhatsApp message sent to {recipient_phone}")
                    return {
                        "success": True,
                        "message_id": response.json().get("messages", [{}])[0].get("id"),
                        "status": "sent"
                    }
                else:
                    logger.error(f"Failed to send WhatsApp message: {response.text}")
                    return {
                        "success": False,
                        "error": response.text,
                        "status": "failed"
                    }
        except Exception as e:
            logger.error(f"Error sending WhatsApp message: {e}")
            return {
                "success": False,
                "error": str(e),
                "status": "error"
            }

    async def send_template_message(
        self,
        recipient_phone: str,
        template_name: str,
        template_language: str = "en",
        parameters: Optional[list] = None
    ) -> dict:
        """Send a template message via WhatsApp.
        
        Args:
            recipient_phone: Recipient phone number
            template_name: Name of approved template
            template_language: Template language code
            parameters: Template parameter values
            
        Returns:
            Response from WhatsApp API
        """
        payload = {
            "messaging_product": "whatsapp",
            "to": recipient_phone,
            "type": "template",
            "template": {
                "name": template_name,
                "language": {
                    "code": template_language
                }
            }
        }
        
        if parameters:
            payload["template"]["components"] = [
                {
                    "type": "body",
                    "parameters": [{"type": "text", "text": str(p)} for p in parameters]
                }
            ]
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.messages_url,
                    json=payload,
                    headers=self.headers,
                    timeout=30.0
                )
                
                if response.status_code in [200, 201]:
                    logger.info(f"WhatsApp template sent to {recipient_phone}")
                    return {
                        "success": True,
                        "message_id": response.json().get("messages", [{}])[0].get("id"),
                        "status": "sent"
                    }
                else:
                    logger.error(f"Failed to send template: {response.text}")
                    return {
                        "success": False,
                        "error": response.text,
                        "status": "failed"
                    }
        except Exception as e:
            logger.error(f"Error sending template: {e}")
            return {
                "success": False,
                "error": str(e),
                "status": "error"
            }

    async def send_reaction(
        self,
        message_id: str,
        emoji: str
    ) -> dict:
        """Send a reaction emoji to a message.
        
        Args:
            message_id: ID of the message to react to
            emoji: Emoji character
            
        Returns:
            Response from WhatsApp API
        """
        payload = {
            "messaging_product": "whatsapp",
            "type": "reaction",
            "reaction": {
                "message_id": message_id,
                "emoji": emoji
            }
        }
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.messages_url,
                    json=payload,
                    headers=self.headers,
                    timeout=30.0
                )
                
                if response.status_code in [200, 201]:
                    logger.info(f"Reaction sent to message {message_id}")
                    return {
                        "success": True,
                        "status": "sent"
                    }
                else:
                    logger.error(f"Failed to send reaction: {response.text}")
                    return {
                        "success": False,
                        "error": response.text,
                        "status": "failed"
                    }
        except Exception as e:
            logger.error(f"Error sending reaction: {e}")
            return {
                "success": False,
                "error": str(e),
                "status": "error"
            }

    async def mark_message_read(
        self,
        message_id: str
    ) -> dict:
        """Mark a message as read.
        
        Args:
            message_id: ID of the message to mark as read
            
        Returns:
            Response from WhatsApp API
        """
        payload = {
            "messaging_product": "whatsapp",
            "type": "read",
            "status": "read",
            "message_id": message_id
        }
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.messages_url,
                    json=payload,
                    headers=self.headers,
                    timeout=30.0
                )
                
                if response.status_code in [200, 201]:
                    logger.info(f"Message {message_id} marked as read")
                    return {
                        "success": True,
                        "status": "read"
                    }
                else:
                    logger.error(f"Failed to mark as read: {response.text}")
                    return {
                        "success": False,
                        "error": response.text
                    }
        except Exception as e:
            logger.error(f"Error marking message as read: {e}")
            return {
                "success": False,
                "error": str(e)
            }

    def validate_webhook_token(self, token: str, verify_token: str) -> bool:
        """Validate webhook verification token.
        
        Args:
            token: Token from webhook verification request
            verify_token: Expected token from environment
            
        Returns:
            True if tokens match, False otherwise
        """
        return token == verify_token
