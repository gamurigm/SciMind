"""
Demo de busqueda semantica RAG - PostgreSQL pgvector
"""
import os
import sys
import asyncio
import asyncpg
from dotenv import load_dotenv

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
load_dotenv()

async def search_demo():
    url = os.getenv("POSTGRES_URL")
    
    # Queries de ejemplo para probar
    queries = [
        "What are the applications of artificial intelligence in education?",
        "machine learning algorithms for classification",
        "deep learning neural networks performance metrics",
    ]
    
    print("=" * 70)
    print("DEMO: BUSQUEDA SEMANTICA CON POSTGRESQL + PGVECTOR")
    print("=" * 70)
    
    # Connect
    conn = await asyncpg.connect(url)
    
    # Import RAG service
    from app.services.rag_service import rag_service
    
    for query in queries:
        print(f"\n{'='*70}")
        print(f"QUERY: {query}")
        print("=" * 70)
        
        # Generate embedding
        embeddings = await rag_service.get_embeddings([query], input_type="query")
        query_vector_str = "[" + ",".join(map(str, embeddings[0])) + "]"
        
        # Search
        results = await conn.fetch(
            """
            SELECT 
                title,
                LEFT(content, 500) as content_preview,
                metadata,
                (embedding <-> $1::vector) as distance
            FROM doc_sections
            ORDER BY distance ASC
            LIMIT 5
            """,
            query_vector_str
        )
        
        print(f"\nTop {len(results)} resultados:\n")
        
        for i, row in enumerate(results, 1):
            # Convert L2 distance to a more intuitive score
            # Lower distance = more similar. We invert it.
            distance = row['distance']
            # Normalize: typical L2 distances range 0-2, so we do max(0, 1 - dist/2)
            similarity_score = max(0, 1 - (distance / 2)) * 100
            
            print(f"--- Resultado {i} ---")
            print(f"Relevancia: {similarity_score:.1f}%")
            print(f"Documento: {row['title']}")
            print(f"Contenido:")
            
            # Clean and format content preview
            content = row['content_preview'].replace('\r\n', ' ').replace('\n', ' ')
            # Wrap text for readability
            words = content.split()
            lines = []
            current_line = "  "
            for word in words:
                if len(current_line) + len(word) < 75:
                    current_line += word + " "
                else:
                    lines.append(current_line)
                    current_line = "  " + word + " "
            lines.append(current_line)
            print("\n".join(lines[:6]))  # Show max 6 lines
            print()
        
        print("-" * 70)
    
    await conn.close()
    print("\n[DEMO COMPLETE]")

if __name__ == "__main__":
    asyncio.run(search_demo())
