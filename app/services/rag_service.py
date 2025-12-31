import os
import logging
from typing import List, Dict, Any, Optional
from nim_client import ModelClientFactory, MODELS
from agents.graph_agent import query_graph

logger = logging.getLogger("scimind.services.rag")

class RAGService:
    """
    Service for Retrieval Augmented Generation.
    Handles embedding generation and (eventually) vector/graph retrieval.
    """
    
    def __init__(self):
        self.client = ModelClientFactory.create_async_client("embedding")
        self.model = MODELS["embedding"]

    async def get_embeddings(self, texts: List[str], input_type: str = "query") -> List[List[float]]:
        """
        Generates embeddings for a list of texts using NVIDIA NIM.
        
        Args:
            texts: List of strings to embed.
            input_type: "query" or "document".
            
        Returns:
            List of embedding vectors.
        """
        if not texts:
            return []
            
        try:
            logger.info(f"Generating embeddings for {len(texts)} items using {self.model}")
            
            # The NVIDIA NIM Embeddings API follows OpenAI's structure but expects extra params for some models
            response = await self.client.embeddings.create(
                input=texts,
                model=self.model,
                extra_body={
                    "input_type": input_type,
                    "truncate": "NONE"
                }
            )
            
            return [item.embedding for item in response.data]
        except Exception as e:
            logger.error(f"Error generating embeddings with NVIDIA NIM: {e}")
            raise e

    async def retrieve(self, query: str, session_id: str, limit: int = 8) -> List[Dict[str, Any]]:
        """
        Retrieves relevant context for a query using a Hybrid approach:
        Semantic search + Knowledge Graph neighbors.
        """
        logger.info(f"Hybrid Retrieval requested: query='{query}', session='{session_id}'")
        
        try:
            # 1. Semantic/Graph Search via query_graph (which uses Graphiti)
            results = await query_graph(session_id, query)
            
            if not results:
                logger.warning("No initial results from graph query.")
                return []

            # 2. Heuristic Reranking/Enrichment: 
            # In a real "Powerful Reranker", we'd use a Cross-Encoder. 
            # For now, we enhance the metadata to ensure the UI has enough info.
            enriched_results = []
            for res in results[:limit]:
                # Deepening context: if source/target exists, we emphasize them
                fact_text = res.get("fact", "")
                source = res.get("source", "Unknown")
                target = res.get("target", "Unknown")
                
                enriched_results.append({
                    "fact": fact_text,
                    "source": source,
                    "target": target,
                    "relevance": "High", # Placeholder for scoring
                    "timestamp": res.get("created_at")
                })
            
            return enriched_results
        except Exception as e:
            logger.error(f"Error in Hybrid RAG retrieval: {e}")
            return []

# Singleton instance
rag_service = RAGService()
