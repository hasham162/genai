"""Embedding utilities for RAG."""

import logging
import numpy as np
from typing import List
import openai

from app.core.config import settings

logger = logging.getLogger(__name__)


class EmbeddingProvider:
    """Interface for embedding providers."""

    async def embed(self, text: str) -> np.ndarray:
        """Embed a single text."""
        raise NotImplementedError

    async def embed_batch(self, texts: List[str]) -> List[np.ndarray]:
        """Embed multiple texts."""
        raise NotImplementedError


class OpenAIEmbedding(EmbeddingProvider):
    """OpenAI embedding provider."""

    def __init__(self, model: str = "text-embedding-3-small"):
        """Initialize with OpenAI model."""
        self.model = model
        self.client = openai.AsyncOpenAI(api_key=settings.llm_api_key)

    async def embed(self, text: str) -> np.ndarray:
        """Embed text using OpenAI."""
        try:
            response = await self.client.embeddings.create(
                input=text,
                model=self.model,
            )
            return np.array(response.data[0].embedding)
        except Exception as e:
            logger.error(f"Embedding failed: {e}")
            # Return random embedding as fallback
            return np.random.rand(1536)

    async def embed_batch(self, texts: List[str]) -> List[np.ndarray]:
        """Embed multiple texts."""
        try:
            response = await self.client.embeddings.create(
                input=texts,
                model=self.model,
            )
            return [np.array(item.embedding) for item in response.data]
        except Exception as e:
            logger.error(f"Batch embedding failed: {e}")
            # Return random embeddings as fallback
            return [np.random.rand(1536) for _ in texts]


class DummyEmbedding(EmbeddingProvider):
    """Dummy embedding for testing."""

    async def embed(self, text: str) -> np.ndarray:
        """Return dummy embedding based on text hash."""
        # For testing: generate consistent embeddings from text
        h = hash(text) % 10000
        return np.random.RandomState(h).randn(1536)

    async def embed_batch(self, texts: List[str]) -> List[np.ndarray]:
        """Return dummy embeddings."""
        return [await self.embed(text) for text in texts]
