import os
import asyncio
import asyncpg
from neo4j import GraphDatabase
from dotenv import load_dotenv

load_dotenv()

# Neo4j Config
NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "password")

# Postgres Config
POSTGRES_URL = os.getenv("POSTGRES_URL", "postgresql://postgres:postgres@localhost:54320/scimind")

async def clean_neo4j():
    print(f"Connecting to Neo4j at {NEO4J_URI}...")
    try:
        driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
        with driver.session() as session:
            print("  Wiping Neo4j data...")
            session.run("MATCH (n) DETACH DELETE n")
        driver.close()
        print("[OK] Neo4j cleaned.")
    except Exception as e:
        print(f"[ERROR] Neo4j cleanup failed: {e}")

async def clean_postgres():
    print(f"Connecting to Postgres for wipe...")
    try:
        conn = await asyncpg.connect(POSTGRES_URL)
        # List tables to truncate. Add more if needed.
        tables = [
            "stored_documents",
            "doc_sections",
            "sessions",
            # Add other tables here e.g. artifacts if they exist in DB
        ]
        
        for table in tables:
            # Check if table exists first to avoid error
            exists = await conn.fetchval(
                "SELECT EXISTS (SELECT FROM information_schema.tables WHERE table_name = $1)",
                table
            )
            if exists:
                print(f"  Truncating {table}...")
                await conn.execute(f"TRUNCATE TABLE {table} CASCADE")
            else:
                print(f"  Skipping {table} (not found)")
                
        await conn.close()
        print("[OK] Postgres cleaned.")
    except Exception as e:
        print(f"[ERROR] Postgres cleanup failed: {e}")

async def main():
    print("WARNING: This will wipe ALL data from connected databases.")
    # In a real CLI we might ask for confirmation, but here we run as requested script.
    
    await clean_neo4j()
    await clean_postgres()

if __name__ == "__main__":
    asyncio.run(main())
