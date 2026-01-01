import asyncio
import os
from app.services.rag_service import rag_service
from dotenv import load_dotenv

load_dotenv()

async def debug_test():
    print("1. Testing Embeddings API...")
    try:
        emb = await rag_service.get_embeddings(["Hello world"])
        print(f"   [OK] Embedding size: {len(emb[0])}")
    except Exception as e:
        print(f"   [FAIL] Embeddings: {e}")
        return

    print("\n2. Testing DB Pool initialization...")
    try:
        pool = await rag_service._get_pg_pool()
        print(f"   [OK] Pool initialized: {pool}")
    except Exception as e:
        print(f"   [FAIL] DB Pool: {e}")
        return

    print("\n3. Testing Vector Search Query...")
    try:
        # Instead of vector_retrieve, let's do a direct test to avoid masking errors
        query_vector = emb[0]
        query_vector_str = "[" + ",".join(map(str, query_vector)) + "]"
        
        async with pool.acquire() as conn:
            print("   Acquired connection, running query...")
            rows = await conn.fetch(
                "SELECT title, content FROM doc_sections ORDER BY embedding <-> $1::vector LIMIT 1",
                query_vector_str
            )
            print(f"   [OK] Found {len(rows)} rows.")
            if rows:
                print(f"   Snippet: {rows[0]['content'][:100]}...")
    except Exception as e:
        print(f"   [FAIL] DB Query: {e}")

if __name__ == "__main__":
    asyncio.run(debug_test())
