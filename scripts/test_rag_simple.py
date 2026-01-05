"""
Test simple de PostgreSQL con timeouts agresivos.
"""
import os
import sys
import asyncio
import asyncpg
from dotenv import load_dotenv

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
load_dotenv()

async def test_simple():
    url = os.getenv("POSTGRES_URL")
    print("=" * 50)
    print("TEST SIMPLE POSTGRESQL + RAG")
    print("=" * 50)
    print(f"URL: {url}")
    
    # Step 1: Connection test with timeout
    print("\n[STEP 1] Testing connection...")
    try:
        conn = await asyncio.wait_for(
            asyncpg.connect(url), 
            timeout=5.0
        )
        print("  -> Connection OK")
    except asyncio.TimeoutError:
        print("  -> TIMEOUT connecting to PostgreSQL!")
        return
    except Exception as e:
        print(f"  -> ERROR: {e}")
        return
    
    # Step 2: Check table
    print("\n[STEP 2] Checking doc_sections table...")
    try:
        count = await asyncio.wait_for(
            conn.fetchval("SELECT COUNT(*) FROM doc_sections"),
            timeout=5.0
        )
        print(f"  -> Found {count} rows")
    except Exception as e:
        print(f"  -> ERROR: {e}")
        await conn.close()
        return
    
    if count == 0:
        print("  -> Table is empty. Run ingest_to_postgres.py first.")
        await conn.close()
        return
    
    # Step 3: Get a sample row
    print("\n[STEP 3] Fetching sample row...")
    try:
        row = await asyncio.wait_for(
            conn.fetchrow(
                "SELECT id, title, LEFT(content, 100) as preview FROM doc_sections LIMIT 1"
            ),
            timeout=5.0
        )
        print(f"  -> Sample: {row['title']}")
        print(f"     Preview: {row['preview'][:80]}...")
    except Exception as e:
        print(f"  -> ERROR: {e}")
        await conn.close()
        return
    
    # Step 4: Test embedding generation
    print("\n[STEP 4] Testing embedding generation...")
    try:
        from app.core.embedding_provider import NVIDIAEmbeddingProvider
        
        provider = NVIDIAEmbeddingProvider()
        test_text = "mechanism to weigh input importance"
        print(f"  -> Generating embedding for conceptual query: '{test_text}'")
        
        embeddings = await asyncio.wait_for(
            provider.get_embeddings([test_text], input_type="query"),
            timeout=30.0
        )
        
        if embeddings:
            print(f"  -> Embedding OK (dim={len(embeddings[0])})")
        else:
            print("  -> No embedding returned")
            await conn.close()
            return
            
    except asyncio.TimeoutError:
        print("  -> TIMEOUT generating embedding!")
        await conn.close()
        return
    except Exception as e:
        print(f"  -> ERROR: {e}")
        import traceback
        traceback.print_exc()
        await conn.close()
        return
    
    # Step 5: Vector search
    print("\n[STEP 5] Testing semantic search...")
    try:
        query_vector_str = "[" + ",".join(map(str, embeddings[0])) + "]"
        
        results = await asyncio.wait_for(
            conn.fetch(
                """
                SELECT title, content, (embedding <-> $1::vector) as distance
                FROM doc_sections
                ORDER BY distance ASC
                LIMIT 3
                """,
                query_vector_str
            ),
            timeout=10.0
        )
        
        print(f"  -> Found {len(results)} results for idea '{test_text}':")
        for i, r in enumerate(results, 1):
            sim = 1 - r['distance'] if r['distance'] else 0
            # Clean content for preview
            preview = r['content'].replace('\n', ' ')[:150]
            print(f"     {i}. [{sim:.3f}] {r['title']}")
            print(f"        Content: \"{preview}...\"")
            
    except Exception as e:
        print(f"  -> ERROR: {e}")
        import traceback
        traceback.print_exc()
    
    await conn.close()
    print("\n" + "=" * 50)
    print("TEST COMPLETE")
    print("=" * 50)

if __name__ == "__main__":
    asyncio.run(test_simple())
