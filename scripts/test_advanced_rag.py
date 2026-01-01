import asyncio
import os
import sys
import logging
from dotenv import load_dotenv

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.rag_service import rag_service

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("scimind.test")

async def test_rag():
    print("\n--- Testing Advanced RAG Service ---")
    
    # Check enviroment
    if not os.getenv("POSTGRES_URL"):
        print("X Error: POSTGRES_URL not found in environment")
        return

    query = "semantic search algorithms"
    print(f"\nQuery: '{query}'")

    try:
        # TEST 1: Standard Vector Search (Cosine)
        print("\n[1] Testing Vector Search (Cosine)...")
        results = await rag_service.vector_retrieve(
            query=query, 
            limit=3,
            similarity_metric="cosine"
        )
        
        if not results:
            print("! No results found. Is the database empty?")
        else:
            for i, res in enumerate(results):
                print(f"   Result {i+1}:")
                print(f"     Title: {res.get('title')}")
                print(f"     Similarity: {res.get('similarity')} (Normalized)")
                print(f"     Distance: {res.get('distance')}")

        # TEST 2: Hybrid Retrieval with LLM Re-ranking
        print("\n[2] Testing Deep Retrieval with LLM Re-ranking...")
        deep_response = await rag_service.deep_retrieve(
            query=query,
            session_id="test-session",
            expand_context=True
        )
        
        print(f"\n> Retrieval Complete!")
        print(f"   Total Results: {deep_response['result_count']}")
        print(f"   Avg Confidence: {deep_response['avg_confidence']}")
        
        print("\n   Top Re-ranked Results:")
        for i, res in enumerate(deep_response['primary_results'][:3]):
            score = res.get('combined_score', res.get('relevance_score'))
            reason = res.get('llm_reason', 'N/A')
            print(f"   #{i+1} Score: {score:.4f} | Source: {res.get('source')} | Type: {res.get('type')}")
            if reason != 'N/A':
                print(f"      LLM Reasoning: {reason}")
                
    except Exception as e:
        print(f"\nX Error during test: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    load_dotenv()
    asyncio.run(test_rag())
