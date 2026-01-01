import asyncio
from app.services.rag_service import rag_service

async def test_retrieval():
    query = "deep learning and transformers"
    print(f"Testing Vector Retrieval for query: '{query}'")
    results = await rag_service.vector_retrieve(query, limit=3)
    
    print(f"\nFound {len(results)} results:")
    for i, res in enumerate(results, 1):
        print(f"{i}. [{res['type']}] {res['title']} (Dist: {res['relevance']})")
        print(f"   Content snippet: {res['content'][:150]}...")
        print("-" * 30)

if __name__ == "__main__":
    asyncio.run(test_retrieval())
