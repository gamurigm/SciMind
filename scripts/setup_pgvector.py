import asyncio
import asyncpg
import os
from dotenv import load_dotenv

load_dotenv()

POSTGRES_URL = os.getenv("POSTGRES_URL", "postgresql://postgres:postgres@localhost:54320/postgres")

async def setup_database():
    """
    Initializes the PostgreSQL database with pgvector extension, doc_sections table,
    and stored_documents table for binary storage.
    """
    POSTGRES_USER = os.getenv("POSTGRES_USER", "postgres")
    POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "postgres")
    POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
    POSTGRES_PORT = os.getenv("POSTGRES_PORT", "54320")
    
    try:
        print(f"Connecting to base database 'postgres' as user '{POSTGRES_USER}'...")
        conn = await asyncpg.connect(
            user=POSTGRES_USER,
            password=POSTGRES_PASSWORD,
            host=POSTGRES_HOST,
            port=POSTGRES_PORT,
            database="postgres"
        )
        
        # Check if scimind db exists
        db_exists = await conn.fetchval("SELECT 1 FROM pg_database WHERE datname = 'scimind'")
        if not db_exists:
            print("Creating database 'scimind'...")
            # Note: CREATE DATABASE cannot be run in a transaction, but asyncpg handles this
            await conn.execute("CREATE DATABASE scimind")
        await conn.close()
        
        print(f"Connecting to 'scimind' database...")
        conn = await asyncpg.connect(
            user=POSTGRES_USER,
            password=POSTGRES_PASSWORD,
            host=POSTGRES_HOST,
            port=POSTGRES_PORT,
            database="scimind"
        )
        
        print("Enabling pgvector extension...")
        await conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
        
        print("Creating table 'doc_sections'...")
        # Create doc_sections (vector storage)
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS doc_sections (
                id SERIAL PRIMARY KEY,
                url TEXT,
                title TEXT,
                content TEXT,
                metadata JSONB,
                embedding vector(2048)
            )
        """)

        print("Creating table 'stored_documents'...")
        # Create stored_documents (binary storage)
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS stored_documents (
                id SERIAL PRIMARY KEY,
                session_id TEXT,
                filename TEXT,
                file_type TEXT,  -- 'pdf', 'latex', 'markdown'
                content_binary BYTEA,
                doi TEXT,
                source_url TEXT,
                created_at TIMESTAMP DEFAULT NOW(),
                metadata JSONB
            )
        """)
        
        print("Creating indexes...")
        await conn.execute("CREATE INDEX IF NOT EXISTS idx_stored_docs_session ON stored_documents(session_id)")
        await conn.execute("CREATE INDEX IF NOT EXISTS idx_stored_docs_doi ON stored_documents(doi)")
        await conn.execute("CREATE INDEX IF NOT EXISTS idx_stored_docs_url ON stored_documents(source_url)")
        
        print("SUCCESS: PostgreSQL Database initialized (with stored_documents).")
        await conn.close()
        
    except Exception as e:
        print(f"ERROR: Could not setup PostgreSQL: {e}")
        print("\nEnsure PostgreSQL is running and accessible.")

if __name__ == "__main__":
    asyncio.run(setup_database())
