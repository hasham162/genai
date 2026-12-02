"""FastAPI main application."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
import os
import logging

# Import API routers
from app.api import chat, products, policies, conversations, orders, evaluation, whatsapp

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="ReplyPilot API",
    description="AI-powered customer chat copilot for Pakistani sellers",
    version="1.0.0",
)

# Configure CORS
origins = [
    "http://localhost:5173",  # Vite dev server
    "http://localhost:3000",  # Alternative frontend port
    "http://127.0.0.1:5173",
    "http://127.0.0.1:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create data directory if it doesn't exist
data_dir = Path(__file__).parent.parent / "data"
data_dir.mkdir(exist_ok=True)

logger.info(f"Data directory: {data_dir}")

# Include routers
app.include_router(chat.router, prefix="/api", tags=["chat"])
app.include_router(products.router, prefix="/api", tags=["products"])
app.include_router(policies.router, prefix="/api", tags=["policies"])
app.include_router(conversations.router, prefix="/api", tags=["conversations"])
app.include_router(orders.router, prefix="/api", tags=["orders"])
app.include_router(evaluation.router, prefix="/api", tags=["evaluation"])
app.include_router(whatsapp.router, tags=["whatsapp"])


@app.get("/")
def read_root():
    """Root endpoint."""
    return {
        "message": "ReplyPilot API",
        "docs": "/docs",
        "version": "1.0.0",
        "integrations": {
            "whatsapp": "/api/whatsapp/health"
        }
    }


@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
