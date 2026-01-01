import asyncio
import os
from app.services.rag_service import rag_service
from dotenv import load_dotenv

load_dotenv()

async def test_retrieval():
    """
    Tests the hybrid retrieval system.
    Note: Requires PostgreSQL and Neo4j to be running.
    """
    query = "semantic search in multi-agent systems"
    session_id = "test_session_123"
    
    print(f"Testing RAG Retrieval with query: '{query}'")
    
    # 1. Test Vector (Postgres)
    print("\n--- Testing Vector Retrieval (PostgreSQL) ---")
    vector_results = await rag_service.retrieve(query, session_id, mode="vector")
    print(f"Found {len(vector_results)} vector results.")
    for i, res in enumerate(vector_results, 1):
        print(f"{i}. [{res['type']}] {res['title']} (Rel: {res['relevance']})")
        print(f"   Excerpt: {res['content'][:100]}...")

    # 2. Test Graph (Neo4j)
    print("\n--- Testing Graph Retrieval (Neo4j) ---")
    graph_results = await rag_service.retrieve(query, session_id, mode="graph")
    print(f"Found {len(graph_results)} graph results.")
    for i, res in enumerate(graph_results, 1):
        print(f"{i}. [{res['type']}] {res['fact'][:100]}...")

    # 3. Test Hybrid
    print("\n--- Testing Hybrid Retrieval ---")
    hybrid_results = await rag_service.retrieve(query, session_id, mode="hybrid")
    print(f"Found {len(hybrid_results)} combined results.")

if __name__ == "__main__":
    asyncio.run(test_retrieval())
