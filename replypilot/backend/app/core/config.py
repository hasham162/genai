"""Configuration management."""

from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings from environment."""

    # LLM Configuration
    llm_api_key: str
    llm_model: str = "gpt-4o-mini"
    llm_provider: str = "openai"
    
    # Embedding Model
    embedding_model: str = "text-embedding-3-small"
    
    # Backend Configuration
    backend_host: str = "0.0.0.0"
    backend_port: int = 8000
    environment: str = "development"
    
    # API Configuration
    api_timeout: int = 30
    max_retries: int = 3
    
    # WhatsApp Configuration
    whatsapp_api_key: str = "your-whatsapp-api-key-here"
    whatsapp_phone_number_id: str = "your-phone-number-id-here"
    whatsapp_business_account_id: str = "your-business-account-id-here"
    whatsapp_webhook_verify_token: str = "replypilot_webhook_token_2024"
    
    # Frontend Configuration
    frontend_url: str = "http://localhost:5173"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
