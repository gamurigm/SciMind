import os
import asyncio
import logging
import json
from typing import List, Dict, Any, Optional, Tuple
import asyncpg
from nim_client import ModelClientFactory, MODELS
from agents.graph_agent import query_graph

logger = logging.getLogger("scimind.services.rag")


class RAGService:
    """
    Advanced RAG Service with Cosine Similarity and LLM Re-ranking.
    
    Features:
    - Cosine similarity for accurate semantic matching
    - LLM-based re-ranking for contextual relevance
    - Hybrid retrieval combining vector + graph search
    """
    
    def __init__(self):
        self.embedding_client = ModelClientFactory.create_async_client("embedding")
        self.rerank_client = ModelClientFactory.create_async_client("screening")  # Fast model for re-ranking
        self.embedding_model = MODELS["embedding"]
        self.rerank_model = MODELS["screening"]
        self.pg_pool: Optional[asyncpg.Pool] = None
        self.pg_url = os.getenv("POSTGRES_URL")

    async def _get_pg_pool(self) -> asyncpg.Pool:
        """Initialize pg pool if not already exists."""
        if not self.pg_pool:
            if not self.pg_url:
                raise ValueError("POSTGRES_URL environment variable is not set")
            try:
                self.pg_pool = await asyncio.wait_for(
                    asyncpg.create_pool(
                        self.pg_url,
                        min_size=1,
                        max_size=10,
                        command_timeout=15.0,
                        timeout=10.0
                    ),
                    timeout=12.0
                )
            except Exception as e:
                logger.error(f"Failed to initialize PostgreSQL pool: {e}")
                raise e
        return self.pg_pool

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
            logger.info(f"Generating embeddings for {len(texts)} items using {self.embedding_model}")
            
            nv_input_type = "query" if input_type == "query" else "passage"
            
            response = await self.embedding_client.embeddings.create(
                input=texts,
                model=self.embedding_model,
                extra_body={
                    "input_type": nv_input_type,
                    "truncate": "NONE"
                }
            )
            
            return [item.embedding for item in response.data]
        except Exception as e:
            logger.error(f"Error generating embeddings with NVIDIA NIM: {e}")
            raise e

    async def vector_retrieve(
        self, 
        query: str, 
        limit: int = 8,
        similarity_metric: str = "cosine"
    ) -> List[Dict[str, Any]]:
        """
        Retrieves relevant text segments using semantic vector search.
        
        Args:
            query: Search query text
            limit: Maximum number of results
            similarity_metric: "cosine" (recommended) or "l2"
            
        Returns:
            List of results with normalized similarity scores [0-1]
        """
        try:
            pool = await self._get_pg_pool()
            
            # 1. Get embedding for the query
            embeddings = await self.get_embeddings([query], input_type="query")
            if not embeddings:
                return []
            
            query_vector_str = "[" + ",".join(map(str, embeddings[0])) + "]"
            
            # 2. Choose similarity metric
            if similarity_metric == "cosine":
                # Cosine distance: <=> operator, range [0, 2], lower = more similar
                # Similarity = 1 - (distance / 2) to normalize to [0, 1]
                distance_query = """
                    SELECT 
                        title, 
                        content, 
                        metadata,
                        (embedding <=> $1::vector) as distance,
                        1 - (embedding <=> $1::vector) / 2 as similarity
                    FROM doc_sections
                    ORDER BY distance ASC
                    LIMIT $2
                """
            else:
                # L2 distance: <-> operator, range [0, inf)
                # We'll normalize using max distance in results
                distance_query = """
                    SELECT 
                        title, 
                        content, 
                        metadata,
                        (embedding <-> $1::vector) as distance,
                        NULL as similarity
                    FROM doc_sections
                    ORDER BY distance ASC
                    LIMIT $2
                """
            
            async with pool.acquire() as conn:
                rows = await conn.fetch(distance_query, query_vector_str, limit)
            
            # 3. Process results
            results = []
            for row in rows:
                if similarity_metric == "cosine":
                    # Cosine similarity already normalized to [0, 1]
                    similarity = float(row["similarity"]) if row["similarity"] else 0.0
                else:
                    # For L2, use exponential decay: e^(-distance)
                    distance = float(row["distance"]) if row["distance"] else float('inf')
                    similarity = max(0.0, min(1.0, 2.71828 ** (-distance / 2)))
                
                # Parse metadata if available
                metadata = {}
                if row["metadata"]:
                    try:
                        metadata = json.loads(row["metadata"]) if isinstance(row["metadata"], str) else row["metadata"]
                    except:
                        pass
                
                results.append({
                    "title": row["title"],
                    "content": row["content"],
                    "source": row["title"],
                    "similarity": round(similarity, 4),
                    "relevance_score": round(similarity, 4),  # Alias for compatibility
                    "distance": float(row["distance"]) if row["distance"] else None,
                    "metadata": metadata,
                    "type": "vector_text",
                    "metric_used": similarity_metric
                })
            
            logger.info(f"Vector search returned {len(results)} results using {similarity_metric} similarity")
            return results
            
        except Exception as e:
            logger.error(f"Error in Vector RAG retrieval: {e}")
            return []

    async def rerank_with_llm(
        self, 
        query: str, 
        candidates: List[Dict[str, Any]], 
        top_k: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Re-ranks candidate results using an LLM to evaluate semantic relevance.
        
        This provides deeper contextual understanding beyond pure vector similarity.
        
        Args:
            query: Original search query
            candidates: List of candidate results from vector search
            top_k: Number of top results to return after re-ranking
            
        Returns:
            Re-ranked list with LLM relevance scores
        """
        if not candidates:
            return []
        
        try:
            # Build the prompt for batch re-ranking
            docs_text = ""
            for i, doc in enumerate(candidates[:10]):  # Limit to top 10 for efficiency
                content_preview = doc.get("content", "")[:500]  # Truncate for API limits
                docs_text += f"\n[DOC_{i}] Title: {doc.get('title', 'N/A')}\nContent: {content_preview}\n"
            
            rerank_prompt = f"""You are a relevance scoring expert for academic research retrieval.

QUERY: "{query}"

CANDIDATE DOCUMENTS:
{docs_text}

TASK: Score each document's relevance to the query on a scale of 0.0 to 1.0.
Consider:
- Direct topic match (methodology, findings, metrics mentioned)
- Semantic similarity (related concepts even if different terminology)
- Information quality (depth, specificity, actionable insights)

RESPOND ONLY with a JSON array of objects, one per document:
[
  {{"doc_id": 0, "score": 0.95, "reason": "Directly addresses the query topic"}},
  {{"doc_id": 1, "score": 0.72, "reason": "Related methodology but different domain"}},
  ...
]"""

            response = await self.rerank_client.chat.completions.create(
                model=self.rerank_model,
                messages=[
                    {"role": "system", "content": "You are a precise relevance scoring system. Return only valid JSON."},
                    {"role": "user", "content": rerank_prompt}
                ],
                temperature=0.1,  # Low temp for consistent scoring
                max_tokens=1000
            )
            
            # Parse LLM response
            llm_output = response.choices[0].message.content.strip()
            
            # Extract JSON from response (handle markdown code blocks)
            if "```json" in llm_output:
                llm_output = llm_output.split("```json")[1].split("```")[0].strip()
            elif "```" in llm_output:
                llm_output = llm_output.split("```")[1].split("```")[0].strip()
            
            try:
                scores = json.loads(llm_output)
            except json.JSONDecodeError:
                logger.warning(f"Failed to parse LLM rerank response: {llm_output[:200]}")
                # Fallback: return original order with vector scores
                return candidates[:top_k]
            
            # Merge LLM scores with candidates
            score_map = {s["doc_id"]: s for s in scores if "doc_id" in s}
            
            reranked = []
            for i, doc in enumerate(candidates[:10]):
                llm_data = score_map.get(i, {"score": doc.get("similarity", 0.5), "reason": "No LLM score"})
                doc_copy = doc.copy()
                doc_copy["llm_relevance_score"] = float(llm_data.get("score", 0.5))
                doc_copy["llm_reason"] = llm_data.get("reason", "")
                doc_copy["combined_score"] = (
                    doc.get("similarity", 0.5) * 0.4 +  # 40% vector similarity
                    doc_copy["llm_relevance_score"] * 0.6  # 60% LLM judgment
                )
                reranked.append(doc_copy)
            
            # Sort by combined score
            reranked.sort(key=lambda x: x["combined_score"], reverse=True)
            
            logger.info(f"LLM re-ranking complete. Top score: {reranked[0]['combined_score']:.3f}")
            return reranked[:top_k]
            
        except Exception as e:
            logger.error(f"Error in LLM re-ranking: {e}")
            # Fallback to original vector ranking
            return sorted(candidates, key=lambda x: x.get("similarity", 0), reverse=True)[:top_k]

    async def retrieve(
        self, 
        query: str, 
        session_id: str, 
        limit: int = 8, 
        mode: str = "hybrid",
        use_reranking: bool = True,
        similarity_metric: str = "cosine"
    ) -> List[Dict[str, Any]]:
        """
        Advanced retrieval with configurable modes and optional LLM re-ranking.
        
        Args:
            query: Search query
            session_id: Session ID for graph queries
            limit: Maximum results per source
            mode: "graph", "vector", or "hybrid"
            use_reranking: Whether to apply LLM re-ranking
            similarity_metric: "cosine" or "l2"
        
        Returns:
            List of relevant documents with detailed scoring
        """
        logger.info(f"Retrieval: query='{query}', mode='{mode}', rerank={use_reranking}, metric={similarity_metric}")
        
        results = []
        vector_results = []
        graph_results_processed = []
        
        try:
            # 1. Vector Search (Text-based semantic with cosine similarity)
            if mode in ["vector", "hybrid"]:
                # Fetch more candidates for re-ranking
                fetch_limit = limit * 2 if use_reranking else limit
                vector_results = await self.vector_retrieve(
                    query, 
                    limit=fetch_limit,
                    similarity_metric=similarity_metric
                )
                
                # Apply LLM re-ranking if enabled
                if use_reranking and vector_results:
                    vector_results = await self.rerank_with_llm(query, vector_results, top_k=limit)
                
                results.extend(vector_results)
            
            # 2. Graph Search (Semantic relationships from Neo4j)
            if mode in ["graph", "hybrid"]:
                raw_graph_results = await query_graph(session_id, query)
                for res in raw_graph_results[:limit]:
                    graph_results_processed.append({
                        "fact": res.get("fact", ""),
                        "source": res.get("source", "Unknown"),
                        "target": res.get("target", "Unknown"),
                        "relevance_score": 1.0,  # Graph relationships are pre-filtered
                        "type": "graph_relation",
                        "metadata": res.get("metadata", {})
                    })
                results.extend(graph_results_processed)
            
            # 3. Build response summary
            summary = {
                "total_results": len(results),
                "vector_count": len(vector_results),
                "graph_count": len(graph_results_processed),
                "mode": mode,
                "reranking_applied": use_reranking and mode in ["vector", "hybrid"],
                "similarity_metric": similarity_metric
            }
            
            logger.info(f"Retrieval complete: {summary}")
            
            return results[:limit * 2]  # Return combined results
            
        except Exception as e:
            logger.error(f"Error in RAG retrieval: {e}")
            return []
    
    async def deep_retrieve(
        self,
        query: str,
        session_id: str,
        expand_context: bool = True
    ) -> Dict[str, Any]:
        """
        Deep retrieval with maximum context extraction.
        
        Returns a comprehensive response with:
        - Primary results with full scoring
        - Related context expansion
        - Source metadata
        - Confidence indicators
        """
        # Get initial results with re-ranking
        primary_results = await self.retrieve(
            query=query,
            session_id=session_id,
            limit=10,
            mode="hybrid",
            use_reranking=True,
            similarity_metric="cosine"
        )
        
        response = {
            "query": query,
            "primary_results": primary_results,
            "result_count": len(primary_results),
            "avg_confidence": 0.0,
            "sources_summary": [],
            "retrieval_metadata": {
                "mode": "hybrid",
                "reranking": True,
                "similarity_metric": "cosine"
            }
        }
        
        # Calculate average confidence
        scores = [r.get("combined_score", r.get("relevance_score", 0.5)) for r in primary_results]
        if scores:
            response["avg_confidence"] = round(sum(scores) / len(scores), 3)
        
        # Extract unique sources
        seen_sources = set()
        for r in primary_results:
            source = r.get("source", r.get("title", "Unknown"))
            if source not in seen_sources:
                seen_sources.add(source)
                response["sources_summary"].append({
                    "source": source,
                    "type": r.get("type", "unknown"),
                    "score": r.get("combined_score", r.get("relevance_score", 0))
                })
        
        return response


# Singleton instance
rag_service = RAGService()
