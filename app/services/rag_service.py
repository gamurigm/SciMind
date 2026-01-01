import logging
from typing import List, Dict, Any, Optional
from app.core.interfaces import IVectorRepository, IEmbeddingProvider, IReranker
from agents.graph_agent import query_graph

logger = logging.getLogger("scimind.services.rag")

class RAGService:
    """
    Orchestrator for RAG operations.
    Follows SRP by delegating to specialized components.
    Follows DIP by accepting abstractions in its constructor.
    """
    
    def __init__(
        self, 
        vector_repo: IVectorRepository, 
        embedding_provider: IEmbeddingProvider, 
        reranker: IReranker
    ):
        self.vector_repo = vector_repo
        self.embedding_provider = embedding_provider
        self.reranker = reranker

    async def retrieve(
        self, 
        query: str, 
        session_id: str, 
        limit: int = 8, 
        mode: str = "hybrid",
        use_reranking: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Orchestrates hybrid retrieval (Vector + Graph).
        """
        results = []
        
        # 1. Vector Retrieval
        if mode in ["vector", "hybrid"]:
            query_vector = await self.embedding_provider.get_embeddings([query])
            if query_vector:
                fetch_limit = limit * 2 if use_reranking else limit
                vector_results = await self.vector_repo.search(query_vector[0], limit=fetch_limit)
                
                if use_reranking and vector_results:
                    vector_results = await self.reranker.rerank(query, vector_results, top_k=limit)
                
                results.extend(vector_results)

        # 2. Graph Retrieval
        if mode in ["graph", "hybrid"]:
            graph_results = await query_graph(session_id, query)
            # Normalize graph results if needed
            results.extend(graph_results[:limit])

        return results[:limit*2]

# For singleton compatibility or manual instantiation elsewhere
# However, the goal is to use DI. 
# We will provide a factory function for FastAPI Depends.
