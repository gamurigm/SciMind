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
        print("Creating doc_sections table if not exists...")
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS doc_sections (
                id SERIAL PRIMARY KEY,
                url TEXT,
                title TEXT,
                content TEXT,
                metadata JSONB,
                embedding vector(1024) -- nvidia/nv-embedqa-e5-v5 uses 1024 dims
            )
        """)
        
        # 3. Create stored_documents table
        print("Creating stored_documents table if not exists...")
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS stored_documents (
                id SERIAL PRIMARY KEY,
                session_id TEXT,
                filename TEXT,
                file_type TEXT,
                content_binary BYTEA,
                doi TEXT,
                source_url TEXT,
                metadata JSONB DEFAULT '{}'::jsonb,
                created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # 4. Create indexes
        print("Creating indexes...")
        await conn.execute("""
            CREATE INDEX IF NOT EXISTS doc_sections_embedding_idx 
            ON doc_sections USING hnsw (embedding vector_l2_ops);
        """)
        await conn.execute("CREATE INDEX IF NOT EXISTS idx_stored_docs_session ON stored_documents(session_id)")
        await conn.execute("CREATE INDEX IF NOT EXISTS idx_stored_docs_doi ON stored_documents(doi)")
        await conn.execute("CREATE INDEX IF NOT EXISTS idx_stored_docs_url ON stored_documents(source_url)")
        
        print("DATABASE INITIALIZED SUCCESSFULLY")
        await conn.close()
    except Exception as e:
        print(f"DATABASE INITIALIZATION FAILED: {e}")

if __name__ == "__main__":
    asyncio.run(init_db())
