import os
import asyncio
import asyncpg
from dotenv import load_dotenv

load_dotenv()

async def init_db():
    url = os.getenv("POSTGRES_URL")
    print(f"Initializing database at: {url}")
    try:
        conn = await asyncpg.connect(url)
        
        # 1. Create pgvector extension
        print("Creating pgvector extension if not exists...")
        await conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
        
        # 2. Create doc_sections table
        print("Dropping existing doc_sections table if exists...")
        await conn.execute("DROP TABLE IF EXISTS doc_sections CASCADE")
        
        print("Creating doc_sections table...")
        await conn.execute("""
            CREATE TABLE doc_sections (
                id SERIAL PRIMARY KEY,
                url TEXT,
                title TEXT,
                content TEXT,
                metadata JSONB,
                embedding vector(1024) -- nvidia/nv-embedqa-e5-v5 uses 1024 dims
            )
        """)
        
        # 3. Create index for vector search
        print("Creating vector index (HNSW) if not exists...")
        await conn.execute("""
            CREATE INDEX IF NOT EXISTS doc_sections_embedding_idx 
            ON doc_sections USING hnsw (embedding vector_l2_ops);
        """)
        
        print("DATABASE INITIALIZED SUCCESSFULLY")
        await conn.close()
    except Exception as e:
        print(f"DATABASE INITIALIZATION FAILED: {e}")

if __name__ == "__main__":
    asyncio.run(init_db())
