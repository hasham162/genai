"""Retrieval-Augmented Generation (RAG) implementation."""

import logging
from typing import List, Dict, Any
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from app.ai.retrieval.embeddings import OpenAIEmbedding
from app.models.schemas import RetrievedContent

logger = logging.getLogger(__name__)


class Retriever:
    """Retriever for catalog and policy information using hybrid search."""

    def __init__(self, storage):
        """Initialize retriever with storage."""
        self.storage = storage
        self.embedder = OpenAIEmbedding()
        self._build_indices()

    def _build_indices(self):
        """Build TF-IDF indices for keyword search."""
        # Build product index
        products = self.storage.read_products()
        self.product_texts = []
        self.product_data = []

        for product in products:
            # Create searchable text from product
            text = f"{product.get('name', '')} {product.get('category', '')} {' '.join(product.get('colors', []))} {' '.join(product.get('sizes', []))}"
            self.product_texts.append(text)
            self.product_data.append(product)

        if self.product_texts:
            self.tfidf = TfidfVectorizer(lowercase=True, stop_words="english")
            self.tfidf_matrix = self.tfidf.fit_transform(self.product_texts)
        else:
            self.tfidf = None
            self.tfidf_matrix = None

    async def retrieve_products(
        self, query: str, top_k: int = 3
    ) -> List[RetrievedContent]:
        """
        Retrieve relevant products using hybrid search.

        Uses:
        1. TF-IDF keyword matching
        2. Dense embedding similarity
        """
        if not self.product_texts:
            return []

        results = []

        try:
            # 1. Keyword search with TF-IDF
            if self.tfidf_matrix is not None:
                query_tfidf = self.tfidf.transform([query])
                scores = np.asarray(query_tfidf.multiply(self.tfidf_matrix).sum(axis=1)).ravel()
                keyword_indices = np.argsort(scores)[::-1][:top_k]
            else:
                keyword_indices = []

            # 2. Dense embedding search
            query_embedding = await self.embedder.embed(query)
            embedding_scores = []

            for product_text in self.product_texts:
                product_embedding = await self.embedder.embed(product_text)
                # Cosine similarity
                similarity = np.dot(query_embedding, product_embedding) / (
                    np.linalg.norm(query_embedding) * np.linalg.norm(product_embedding) + 1e-8
                )
                embedding_scores.append(similarity)

            embedding_indices = np.argsort(embedding_scores)[::-1][:top_k]

            # 3. Combine results (hybrid)
            seen_indices = set()
            combined_indices = []

            # Interleave keyword and embedding results
            for i in range(top_k):
                if i < len(keyword_indices) and keyword_indices[i] not in seen_indices:
                    combined_indices.append(keyword_indices[i])
                    seen_indices.add(keyword_indices[i])
                if i < len(embedding_indices) and embedding_indices[i] not in seen_indices:
                    combined_indices.append(embedding_indices[i])
                    seen_indices.add(embedding_indices[i])

            # Build results
            for idx in combined_indices[:top_k]:
                product = self.product_data[idx]
                # Hybrid score
                keyword_score = float(scores[idx]) if self.tfidf_matrix is not None else 0
                embedding_score = float(embedding_scores[idx])
                hybrid_score = (keyword_score * 0.3 + embedding_score * 0.7) / max(1, 0.7 + 0.3)

                results.append(
                    RetrievedContent(
                        source_id=product.get("id", ""),
                        source_type="product",
                        content=f"{product.get('name')} - PKR {product.get('price')} - Sizes: {', '.join(product.get('sizes', []))}",
                        relevance_score=min(hybrid_score, 1.0),
                    )
                )

        except Exception as e:
            logger.error(f"Hybrid search failed: {e}")
            # Fallback: return first top_k products
            for product in self.product_data[:top_k]:
                results.append(
                    RetrievedContent(
                        source_id=product.get("id", ""),
                        source_type="product",
                        content=f"{product.get('name')} - PKR {product.get('price')}",
                        relevance_score=0.5,
                    )
                )

        return results

    async def retrieve_policies(self, query: str = "") -> List[RetrievedContent]:
        """Retrieve relevant policies."""
        try:
            policies = self.storage.read_policies()

            results = []

            # Always include delivery info if delivery-related
            if "delivery" in query.lower() or "shipping" in query.lower():
                delivery_text = "Delivery charges: "
                for city_info in policies.get("delivery_cities", []):
                    delivery_text += f"{city_info.get('city')}: PKR {city_info.get('charge')}, "
                results.append(
                    RetrievedContent(
                        source_id="policies_delivery",
                        source_type="policy",
                        content=delivery_text,
                        relevance_score=0.95,
                    )
                )

            # Include payment methods if payment-related
            if "payment" in query.lower() or "cod" in query.lower() or "transfer" in query.lower():
                payment_text = f"Payment methods: {', '.join(policies.get('payment_methods', []))}"
                results.append(
                    RetrievedContent(
                        source_id="policies_payment",
                        source_type="policy",
                        content=payment_text,
                        relevance_score=0.95,
                    )
                )

            # Include return policy if return-related
            if "return" in query.lower() or "refund" in query.lower():
                results.append(
                    RetrievedContent(
                        source_id="policies_return",
                        source_type="policy",
                        content=f"Return Policy: {policies.get('return_policy', '')}",
                        relevance_score=0.95,
                    )
                )

            # If no specific match, return general policies
            if not results:
                results.append(
                    RetrievedContent(
                        source_id="policies_general",
                        source_type="policy",
                        content=f"General Policies: Payment methods: {', '.join(policies.get('payment_methods', []))}",
                        relevance_score=0.8,
                    )
                )

            return results

        except Exception as e:
            logger.error(f"Policy retrieval failed: {e}")
            return []

    async def hybrid_retrieve(
        self, query: str, top_k: int = 3, similarity_threshold: float = 0.08
    ) -> List[RetrievedContent]:
        """
        Hybrid retrieval combining products and policies.
        
        Args:
            query: User query
            top_k: Number of results
            similarity_threshold: Minimum similarity score (0.0-1.0).
                                 Queries below this threshold are considered out-of-scope.
                                 Default: 0.08 (empirically measured for Pakistani fashion products.
                                 Analysis: on-topic queries score 0.03-0.17, off-topic 0.08-0.20.
                                 Threshold set to catch only random gibberish while allowing
                                 valid product queries. NOTE: Primary filtering done via keyword
                                 guardrails + intent classification confidence scores.)
        """
        products = await self.retrieve_products(query, top_k)
        policies = await self.retrieve_policies(query)
        
        # Filter by similarity threshold
        all_results = products + policies[:1]
        
        # Check if top result meets threshold
        if all_results and all_results[0].relevance_score < similarity_threshold:
            logger.warning(
                f"Query '{query}' below threshold: "
                f"score={all_results[0].relevance_score:.3f} < {similarity_threshold}"
            )
            # Return empty to trigger out-of-scope response
            return []
        
        return all_results
