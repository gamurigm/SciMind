"""
Script para limpiar duplicados y problemas en el grafo de conocimiento.
Ejecutar después de corregir el código para limpiar datos existentes.
"""
import sys
import os

# Agregar el directorio raíz al path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.repositories.graph_repository import graph_repo

def clean_session_graph(session_id: str):
    """Limpia y corrige el grafo de una sesión específica."""
    print(f"Limpiando grafo para sesión: {session_id}")
    
    # 1. Eliminar auto-referencias (Paper DISCUSSES Paper mismo)
    print("  - Eliminando auto-referencias...")
    graph_repo.graph.query("""
        MATCH (p:Paper {session_id: $session_id})-[r:DISCUSSES]->(p)
        DELETE r
    """, {"session_id": session_id})
    
    # 2. Consolidar nodos Document duplicados en uno solo
    print("  - Consolidando nodos Document...")
    result = graph_repo.graph.query("""
        MATCH (d:Document {session_id: $session_id})
        RETURN d.id as doc_id, count(*) as count
    """, {"session_id": session_id})
    
    if result and len(result) > 1:
        # Crear un único nodo Document
        new_doc_id = f"doc_{session_id}"
        graph_repo.graph.query("""
            MATCH (old:Document {session_id: $session_id})
            WHERE old.id <> $new_doc_id
            MATCH (old)-[r:MENTIONS]->(e)
            WITH old, e, r
            MERGE (new:Document {session_id: $session_id, id: $new_doc_id})
            SET new.title = 'SLR Research Session',
                new:__Entity__
            MERGE (new)-[:MENTIONS]->(e)
            DELETE r, old
        """, {"session_id": session_id, "new_doc_id": new_doc_id})
        print(f"    Consolidado {len(result)} nodos Document en 1")
    
    # 3. Eliminar nodos huérfanos
    print("  - Eliminando nodos huérfanos...")
    result = graph_repo.graph.query("""
        MATCH (n {session_id: $session_id})
        WHERE NOT (n)-[]-() 
          AND NOT n:Document 
          AND NOT n:Paper 
          AND NOT n:Author 
          AND NOT n:Year
        WITH n
        DELETE n
        RETURN count(n) as deleted
    """, {"session_id": session_id})
    
    if result and result[0].get('deleted', 0) > 0:
        print(f"    Eliminados {result[0]['deleted']} nodos huérfanos")
    
    # 4. Eliminar papers duplicados (misma title)
    print("  - Eliminando papers duplicados...")
    result = graph_repo.graph.query("""
        MATCH (p:Paper {session_id: $session_id})
        WITH p.title as title, collect(p) as papers
        WHERE size(papers) > 1
        UNWIND tail(papers) as duplicate
        DETACH DELETE duplicate
        RETURN count(duplicate) as deleted
    """, {"session_id": session_id})
    
    if result and result[0].get('deleted', 0) > 0:
        print(f"    Eliminados {result[0]['deleted']} papers duplicados")
    
    # 5. Estadísticas finales
    print("  - Estadísticas finales:")
    stats = graph_repo.graph.query("""
        MATCH (n {session_id: $session_id})
        WITH labels(n)[0] as label, count(*) as count
        RETURN label, count
        ORDER BY count DESC
    """, {"session_id": session_id})
    
    for row in stats:
        print(f"    {row['label']}: {row['count']}")
    
    print("✓ Limpieza completada")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python clean_graph_duplicates.py <session_id>")
        print("Ejemplo: python clean_graph_duplicates.py graph_slr_b76b6a8a")
        sys.exit(1)
    
    session_id = sys.argv[1]
    clean_session_graph(session_id)
