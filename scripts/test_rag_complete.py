"""
Test completo del RAG de PostgreSQL.
Verifica conexion, datos existentes y busqueda vectorial.
"""
import os
import sys
import asyncio
import asyncpg
from dotenv import load_dotenv

# Add parent to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
load_dotenv()

async def test_complete_rag():
    url = os.getenv("POSTGRES_URL")
    print("=" * 60)
    print("[TEST] COMPLETO DEL RAG DE POSTGRESQL")
    print("=" * 60)
    print(f"\n[URL] {url}\n")
    
    try:
        # 1. Test connection
        print("[1] Probando conexion...")
        conn = await asyncpg.connect(url)
        print("    [OK] Conexion exitosa!")
        
        # 2. Check if table exists and has data
        print("\n[2] Verificando tabla doc_sections...")
        try:
            count = await conn.fetchval("SELECT COUNT(*) FROM doc_sections")
            print(f"    [OK] Tabla existe con {count} registros")
        except Exception as e:
            print(f"    [ERROR] {e}")
            print("    [TIP] Probablemente la tabla no existe. Ejecuta setup_pgvector.py primero.")
            await conn.close()
            return
        
        if count == 0:
            print("\n    [WARN] La tabla esta vacia. Necesitas ingerir documentos primero.")
            print("          Ejecuta: python scripts/ingest_to_postgres.py")
            await conn.close()
            return
        
        # 3. Show sample data
        print("\n[3] Mostrando datos de muestra...")
        rows = await conn.fetch(
            """
            SELECT id, title, 
                   LEFT(content, 150) as content_preview,
                   metadata,
                   array_length(embedding::real[], 1) as embedding_dim
            FROM doc_sections
            LIMIT 3
            """
        )
        
        for i, row in enumerate(rows, 1):
            print(f"\n    [DOC {i}]")
            print(f"       ID: {row['id']}")
            print(f"       Titulo: {row['title']}")
            print(f"       Preview: {row['content_preview']}...")
            print(f"       Dim Embedding: {row['embedding_dim']}")
        
        # 4. Test vector search
        print("\n[4] Probando busqueda vectorial...")
        
        # Import RAG service for embeddings
        from app.services.rag_service import rag_service
        
        test_query = "machine learning neural networks"
        print(f"    Query: '{test_query}'")
        
        # Get embedding for query
        embeddings = await rag_service.get_embeddings([test_query], input_type="query")
        if not embeddings:
            print("    [ERROR] No se pudo generar embedding para la query")
            await conn.close()
            return
        
        print(f"    [OK] Embedding generado (dim={len(embeddings[0])})")
        
        # Format vector for pgvector
        query_vector_str = "[" + ",".join(map(str, embeddings[0])) + "]"
        
        # Search
        results = await conn.fetch(
            """
            SELECT title, LEFT(content, 200) as preview, 
                   (embedding <-> $1::vector) as distance
            FROM doc_sections
            ORDER BY distance ASC
            LIMIT 5
            """,
            query_vector_str
        )
        
        print(f"\n    [RESULTS] Top 5 resultados:")
        for i, row in enumerate(results, 1):
            similarity = 1 - row['distance'] if row['distance'] is not None else 0
            print(f"\n    {i}. [SIM: {similarity:.3f}] {row['title']}")
            print(f"       {row['preview'][:100]}...")
        
        print("\n" + "=" * 60)
        print("[SUCCESS] TEST COMPLETO EXITOSO!")
        print("=" * 60)
        
        await conn.close()
        
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_complete_rag())
