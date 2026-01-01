"""
Graph Agent - LangChain LLMGraphTransformer Integration for SciMind
Handles knowledge graph construction and semantic querying.
Uses LLMGraphTransformer for reliable entity/relationship extraction.
"""
import os
import uuid
import itertools
from typing import Dict, Any, List, Optional
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

# Neo4j Configuration
NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "password")

# NVIDIA NIM Configuration
NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY") or os.getenv("NVIDIA_API_KEY_GENERAL")
NVIDIA_BASE_URL = os.getenv("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1")

# Set environment for LangChain OpenAI compatibility
os.environ["OPENAI_API_KEY"] = NVIDIA_API_KEY or ""
os.environ["OPENAI_API_BASE"] = NVIDIA_BASE_URL

# ============================================================================
# IMPORTS
# ============================================================================
from langchain_community.graphs import Neo4jGraph
from langchain_experimental.graph_transformers import LLMGraphTransformer
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from langchain_nvidia_ai_endpoints import ChatNVIDIA
from neo4j import GraphDatabase


# ============================================================================
# ============================================================================
# NVIDIA LLM WRAPPER (Using Native ChatNVIDIA with Patch)
# ============================================================================
def get_nvidia_llm(temperature: float = 0.1) -> ChatNVIDIA:
    """
    Returns a native ChatNVIDIA model.
    Uses meta/llama-3.1-405b-instruct or meta/llama-3.1-70b-instruct 
    for excellent scientific extraction.
    
    Includes a monkeypatch for with_structured_output to support LLMGraphTransformer.
    """
    from nim_client import MODELS, KEY_GENERAL
    
    # meta/llama-3.1-405b-instruct is very powerful for extraction
    model_name = MODELS.get("writing", "meta/llama-3.1-405b-instruct")
    
    llm = ChatNVIDIA(
        model=model_name,
        temperature=temperature,
        api_key=NVIDIA_API_KEY or KEY_GENERAL,
        max_tokens=4096,
    )
    
    # MONKEYPATCH: ChatNVIDIA.with_structured_output doesn't support include_raw=True
    # LLMGraphTransformer (LangChain Experimental 0.4.x) requires it.
    original_with_structured_output = llm.with_structured_output
    
    # Remove include_raw if present as ChatNVIDIA fails on it
    # But simulate the behavior by wrapping the output in a dict
    def patched_with_structured_output(schema, **kwargs):
        should_include_raw = kwargs.pop("include_raw", False)
        runnable = original_with_structured_output(schema, **kwargs)
        if should_include_raw:
            # We wrap the runnable to return the expected dict structure
            return runnable | (lambda x: {"parsed": x, "raw": None})
        return runnable
    
    # Use object.__setattr__ to bypass Pydantic's protection
    object.__setattr__(llm, 'with_structured_output', patched_with_structured_output)
    
    return llm


# ============================================================================
# GRAPH TRANSFORMER SETUP
# ============================================================================
def get_graph_transformer() -> LLMGraphTransformer:
    """
    Creates an LLMGraphTransformer configured for scientific paper extraction.
    Extracts: Methodology, Finding, Metric, Theory, Algorithm, Dataset, Author
    """
    llm = get_nvidia_llm(temperature=0)
    
    # Define allowed node types for scientific research
    allowed_nodes = [
        "Paper", "Author", "Methodology", "Algorithm", "Framework",
        "Finding", "Result", "Metric", "Dataset", "Theory", 
        "Problem", "Limitation", "Category", "Year"
    ]
    
    # Define allowed relationship types
    allowed_relationships = [
        "AUTHORED_BY", "CO_AUTHORED_WITH", "USES_METHOD", "USES_ALGORITHM",
        "PROPOSES", "ACHIEVES_RESULT", "EVALUATED_ON", "ADDRESSES_PROBLEM",
        "HAS_LIMITATION", "BASED_ON_THEORY", "OUTPERFORMS", "COMPARED_TO",
        "PUBLISHED_IN", "IN_CATEGORY", "CITES", "RELATED_TO"
    ]
    
    return LLMGraphTransformer(
        llm=llm,
        allowed_nodes=allowed_nodes,
        allowed_relationships=allowed_relationships,
        node_properties=["description"],  # Force LLM to extract descriptions for all entities
        relationship_properties=True,  # Extract relationship properties
    )


# ============================================================================
# NEO4J GRAPH CONNECTION
# ============================================================================
def get_neo4j_graph() -> Neo4jGraph:
    """Get a Neo4jGraph instance connected to the database."""
    graph = Neo4jGraph(
        url=NEO4J_URI,
        username=NEO4J_USER,
        password=NEO4J_PASSWORD,
        refresh_schema=False,
        enhanced_schema=False
    )
    
    # MONKEYPATCH: Disable refresh_schema as it requires APOC which might be missing
    def mock_refresh_schema():
        pass
    
    graph.refresh_schema = mock_refresh_schema
    return graph


# ============================================================================
# FULLTEXT INDEX CREATION
# ============================================================================
def create_fulltext_index():
    """Create fulltext index for efficient entity search."""
    driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
    
    try:
        with driver.session() as session:
            # Check if index exists first
            result = session.run("SHOW INDEXES")
            existing = [r["name"] for r in result]
            
            if "fulltext_entity_id" not in existing:
                session.run("""
                    CREATE FULLTEXT INDEX `fulltext_entity_id` 
                    FOR (n:__Entity__) 
                    ON EACH [n.id]
                """)
                print("SUCCESS: Created fulltext_entity_id index")
            else:
                print("INFO: fulltext_entity_id index already exists")
                
    except Exception as e:
        print(f"Warning: Could not create fulltext index: {e}")
    finally:
        driver.close()


# ============================================================================
# DETERMINISTIC METADATA RELATIONSHIPS
# ============================================================================
def add_metadata_relationships(session_id: str, paper_data: dict, graph: Neo4jGraph):
    """
    Add deterministic metadata relationships that don't require LLM extraction.
    Creates: Author nodes, Year nodes, Category nodes, Co-authorship mesh.
    """
    title = paper_data.get('title', 'Unknown Paper').strip()
    year = paper_data.get('year')
    authors = paper_data.get('authors', [])
    
    # Normalize authors to list
    if isinstance(authors, str):
        authors = [a.strip() for a in authors.split(',')]
    
    # Clean authors (remove empty and too long names)
    clean_authors = [a.strip() for a in authors if a and len(a.strip()) < 100]

    # Normalize title for the ID (lowercase) to ensure consistent merging
    paper_id = title.lower()
    
    try:
        # 1. Create Paper node with metadata (Master Node)
        # We use a normalized lowercase 'id' as the primary key
        graph.query("""
            MERGE (p:Paper {id: $paper_id})
            SET p.title = $title,
                p.session_id = $session_id,
                p.year = $year,
                p.summary = $summary,
                p.indexed_at = datetime(),
                p:__Entity__
        """, {
            "paper_id": paper_id,
            "title": title, 
            "session_id": session_id, 
            "year": str(year) if year else None,
            "summary": paper_data.get("abstract") or paper_data.get("summary") or (paper_data.get("content", "")[:500] + "...")
        })
        
        # 2. Create Year node and relationship
        if year:
            graph.query("""
                MATCH (p:Paper {id: $paper_id})
                MERGE (y:Year {id: $year})
                SET y.value = $year
                MERGE (p)-[:PUBLISHED_IN]->(y)
            """, {"paper_id": paper_id, "year": str(year)})
        
        # 3. Create Author nodes and AUTHORED_BY relationships
        for author in clean_authors:
            graph.query("""
                MATCH (p:Paper {id: $paper_id})
                MERGE (a:Author {id: $author})
                SET a.name = $author
                MERGE (p)-[:AUTHORED_BY]->(a)
            """, {"paper_id": paper_id, "author": author})
        
        # 4. Create CO_AUTHORED_WITH relationships (full mesh)
        if len(clean_authors) > 1:
            for a1, a2 in itertools.combinations(clean_authors, 2):
                graph.query("""
                    MERGE (a1:Author {id: $name1})
                    MERGE (a2:Author {id: $name2})
                    MERGE (a1)-[:CO_AUTHORED_WITH]-(a2)
                """, {"name1": a1, "name2": a2})
        
        # 5. Categories (from structure_data if available)
        struct = paper_data.get('structure_data', {})
        if isinstance(struct, str):
            import json
            try:
                struct = json.loads(struct)
            except:
                struct = {}
        
        categories = paper_data.get('categories') or struct.get('categories') or struct.get('primary_category')
        if isinstance(categories, str):
            categories = [categories]
        
        if categories:
            for cat in categories:
                if cat:
                    graph.query("""
                        MATCH (p:Paper {id: $paper_id})
                        MERGE (c:Category {id: $cat})
                        SET c.name = $cat
                        MERGE (p)-[:IN_CATEGORY]->(c)
                    """, {"paper_id": paper_id, "cat": str(cat)})
        
        print(f"  [OK] Added metadata for: {title[:50]}...")
    except Exception as e:
        print(f"  [Error] Error adding metadata for {title}: {e}")


# ============================================================================
# MANUAL STORAGE (Bypassing APOC)
# ============================================================================
def manual_add_graph_documents(graph_documents, graph: Neo4jGraph, include_source: bool = False):
    """
    Manually add graph documents to Neo4j using standard Cypher.
    Bypasses the need for APOC procedures.
    """
    for doc in graph_documents:
        # 1. Add Nodes
        for node in doc.nodes:
            # NORMALIZATION: If node is a Paper, lowercase the id
            node_id = node.id
            if node.type == "Paper":
                node_id = node_id.lower()
                
            query = f"""
                MERGE (n:`{node.type}` {{id: $id}})
                SET n:`__Entity__`
                SET n += $properties
            """
            graph.query(query, {"id": node_id, "properties": node.properties})
        
        # 2. Add Relationships
        for rel in doc.relationships:
            # Normalize source/target if they are Papers
            source_id = rel.source.id
            if rel.source.type == "Paper":
                source_id = source_id.lower()
                
            target_id = rel.target.id
            if rel.target.type == "Paper":
                target_id = target_id.lower()
                
            query = f"""
                MATCH (s:`{rel.source.type}` {{id: $source_id}})
                MATCH (t:`{rel.target.type}` {{id: $target_id}})
                MERGE (s)-[r:`{rel.type}`]->(t)
                SET r += $properties
            """
            graph.query(query, {
                "source_id": source_id, 
                "target_id": target_id, 
                "properties": rel.properties
            })
            
        # 3. Handle Source Linking (if requested and document has metadata)
        if include_source and hasattr(doc, 'source'):
            source_doc = doc.source
            source_title = source_doc.metadata.get("source_title", "Unknown")
            
            # Create Document node and MENTIONS relationships
            graph.query("""
                MERGE (d:Document {id: $doc_id})
                SET d.source = $source,
                    d.session_id = $session_id
            """, {
                "doc_id": source_doc.metadata.get("source", source_title),
                "source": source_title,
                "session_id": source_doc.metadata.get("session_id")
            })
            
            for node in doc.nodes:
                graph.query(f"""
                    MATCH (d:Document {{id: $doc_id}})
                    MATCH (n:`{node.type}` {{id: $node_id}})
                    MERGE (d)-[:MENTIONS]->(n)
                """, {
                    "doc_id": source_doc.metadata.get("source", source_title),
                    "node_id": node.id
                })


# ============================================================================
# CONNECT EXTRACTED ENTITIES TO PAPER
# ============================================================================
def connect_entities_to_paper(title: str, graph: Neo4jGraph):
    """
    Connect all extracted entities from a Document to its Paper node.
    Uses the MENTIONS relationship created by include_source=True.
    """
    paper_id = title.lower()
    
    try:
        # Find Document nodes that mention this paper and create DISCUSSES relationships
        graph.query("""
            MATCH (p:Paper {id: $paper_id})
            MATCH (d:Document)-[:MENTIONS]->(e)
            WHERE d.source CONTAINS $title OR d.id CONTAINS $title
            MERGE (p)-[:DISCUSSES]->(e)
        """, {"paper_id": paper_id, "title": title})
        
        # Alternative: Connect any Entity in the same session
        graph.query("""
            MATCH (p:Paper {id: $paper_id})
            MATCH (e:__Entity__)
            WHERE e.source_title = $title
            MERGE (p)-[:EXTRACTS]->(e)
        """, {"paper_id": paper_id, "title": title})
        
    except Exception as e:
        print(f"  Warning: Could not connect entities to paper: {e}")


# ============================================================================
# PAPER SIMILARITY (Shared Entities)
# ============================================================================
def create_paper_similarity(session_id: str, graph: Neo4jGraph):
    """
    Create RELATED_TO relationships between papers that share entities.
    Weight indicates number of shared entities.
    """
    try:
        graph.query("""
            MATCH (p1:Paper {session_id: $session_id})-[:DISCUSSES|EXTRACTS]->(common)<-[:DISCUSSES|EXTRACTS]-(p2:Paper {session_id: $session_id})
            WHERE p1 <> p2
            WITH p1, p2, count(common) as shared
            MERGE (p1)-[r:RELATED_TO]-(p2)
            SET r.shared_entities = shared
        """, {"session_id": session_id})
        print(f"  [OK] Created paper similarity relationships")
    except Exception as e:
        print(f"  Warning: Could not create paper similarity: {e}")


# ============================================================================
# MAIN EXTRACTION FUNCTION
# ============================================================================
def extract_and_store_graph(
    paper_data: dict,
    session_id: str,
    graph: Neo4jGraph,
    transformer: LLMGraphTransformer
) -> bool:
    """
    Extract entities and relationships from a paper and store in Neo4j.
    
    Args:
        paper_data: Dictionary with paper metadata and content
        session_id: Research session identifier
        graph: Neo4jGraph instance
        transformer: LLMGraphTransformer instance
    
    Returns:
        True if successful, False otherwise
    """
    title = paper_data.get('title', 'Unknown').strip()
    content = paper_data.get('content', '') or paper_data.get('abstract', '')
    
    if not content:
        print(f"  [Warning] No content for: {title}")
        return False
    
    try:
        # 1. Split content into chunks for better extraction
        print(f"  DEBUG: Splitting text for {title}...")
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=2000,
            chunk_overlap=200
        )
        
        # Create document with metadata
        full_text = f"""
PAPER TITLE: {title}
AUTHORS: {paper_data.get('authors', 'Unknown')}
YEAR: {paper_data.get('year', 'Unknown')}

EXTRACTION INSTRUCTIONS:
1. Identify key scientific entities (Methodologies, Algorithms, Findings, Metrics, Datasets).
2. For EVERY entity, provide a brief 'description' property (1-2 sentences) explaining its significance in this paper.
3. Link entities to the PAPER TITLE using 'DISCUSSES' or specific scientific verbs.

RESEARCH CONTENT:
{content[:8000]}  
"""
        # Note: Limiting to 8000 chars to avoid token limits
        
        documents = text_splitter.create_documents(
            texts=[full_text],
            metadatas=[{
                "source": title,
                "source_title": title,
                "session_id": session_id,
                "year": str(paper_data.get('year', '')),
            }]
        )
        
        print(f"  -> Extracting from {len(documents)} chunks...")
        
        # 2. Extract graph documents using LLMGraphTransformer
        print("  DEBUG: Calling transformer.convert_to_graph_documents...")
        graph_documents = transformer.convert_to_graph_documents(documents)
        print(f"  DEBUG: Extraction done. Documents: {len(graph_documents)}")
        
        # 3. Add to Neo4j with source linking (Manual implementation to skip APOC)
        print("  DEBUG: Adding documents to graph (Manual mode)...")
        manual_add_graph_documents(
            graph_documents,
            graph,
            include_source=True
        )
        
        # Count what was extracted
        total_nodes = sum(len(gd.nodes) for gd in graph_documents)
        total_rels = sum(len(gd.relationships) for gd in graph_documents)
        
        print(f"  [OK] Extracted: {total_nodes} nodes, {total_rels} relationships")
        
        # 4. Add deterministic metadata
        add_metadata_relationships(session_id, paper_data, graph)
        
        # 5. Connect entities to paper
        connect_entities_to_paper(title, graph)
        
        return True
        
    except Exception as e:
        # import traceback
        # traceback.print_exc()
        print(f"  [Error] Extraction failed for {title}: {e}")
        return False


# ============================================================================
# LANGGRAPH NODE (Main Entry Point)
# ============================================================================
async def graph_node(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    LangGraph node that processes approved papers and adds them to the knowledge graph.
    Uses LLMGraphTransformer for reliable entity/relationship extraction.
    """
    print("\n" + "="*60)
    print("  GRAPH AGENT: Building Knowledge Graph (LangChain Mode)")
    print("="*60)
    
    # Extract state
    if isinstance(state, dict):
        papers = state.get("papers", [])
        session_id = state.get("graph_session_id")
        reasoning_traces = state.get("reasoning_traces", [])
    else:
        papers = state.papers
        session_id = state.graph_session_id
        reasoning_traces = state.reasoning_traces
    
    # Ensure papers are dict-like
    papers_dict = [p.model_dump() if hasattr(p, 'model_dump') else p for p in papers]
    approved_papers = [
        p for p in papers_dict 
        if p.get("status") == "approved" and (p.get("content") or p.get("abstract"))
    ]
    
    if not approved_papers:
        print("No approved papers with content found")
        return {"current_step": "write"}
    
    if not session_id:
        session_id = f"research_{uuid.uuid4().hex[:8]}"
    
    print(f"Processing {len(approved_papers)} papers (Session: {session_id})")
    
    try:
        # Initialize components
        print("DEBUG: Getting Neo4j graph...")
        graph = get_neo4j_graph()
        print("DEBUG: Getting Graph Transformer...")
        transformer = get_graph_transformer()
        
        # Create fulltext index (idempotent)
        print("DEBUG: Creating fulltext index...")
        create_fulltext_index()
        
        # Process each paper
        success_count = 0
        for i, paper in enumerate(approved_papers, 1):
            print(f"\nDEBUG: Processing paper {i}/{len(approved_papers)}: {paper.get('title', 'Unknown')}")
            
            if extract_and_store_graph(paper, session_id, graph, transformer):
                success_count += 1
        
        # Create paper similarity relationships
        create_paper_similarity(session_id, graph)
        
        # graph.refresh_schema() # Removed as it requires APOC
        
        print(f"\nKnowledge Graph Complete: {success_count}/{len(approved_papers)} papers indexed")
        
        return {
            "graph_session_id": session_id,
            "current_step": "write",
            "reasoning_traces": reasoning_traces + [
                f"Graph Agent: Added {success_count}/{len(approved_papers)} papers to knowledge graph (session: {session_id})"
            ]
        }
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f"\nGraph construction error: {e}")
        return {
            "graph_session_id": session_id,
            "current_step": "write",
            "reasoning_traces": reasoning_traces + [f"Graph Agent Error: {str(e)}"]
        }


# ============================================================================
# GRAPH QUERY FUNCTION
# ============================================================================
async def query_graph(session_id: str, query: str) -> List[Dict[str, Any]]:
    """
    Query the knowledge graph for semantic relationships.
    Uses fulltext search and graph traversal.
    
    Args:
        session_id: Research session ID
        query: Natural language query
    
    Returns:
        List of relevant facts/relationships
    """
    try:
        graph = get_neo4j_graph()
        
        # Hybrid query: fulltext + graph traversal
        results = graph.query("""
            CALL db.index.fulltext.queryNodes('fulltext_entity_id', $query, {limit: 5})
            YIELD node, score
            MATCH (node)-[r]-(related)
            RETURN 
                node.id as entity,
                type(r) as relationship,
                related.id as related_entity,
                score
            LIMIT 50
        """, {"query": query})
        
        return results
        
    except Exception as e:
        print(f"Query error: {e}")
        return []


# ============================================================================
# UTILITY: Clear Session Graph
# ============================================================================
def clear_session(session_id: str):
    """Delete all nodes and relationships for a specific session."""
    try:
        graph = get_neo4j_graph()
        result = graph.query("""
            MATCH (n {session_id: $session_id})
            DETACH DELETE n
            RETURN count(n) as deleted
        """, {"session_id": session_id})
        print(f"Deleted {result[0]['deleted']} nodes from session {session_id}")
    except Exception as e:
        print(f"Clear session error: {e}")


# ============================================================================
# UTILITY: Get Graph Statistics
# ============================================================================
def get_graph_stats(session_id: Optional[str] = None) -> Dict[str, Any]:
    """Get statistics about the knowledge graph."""
    try:
        graph = get_neo4j_graph()
        
        # Node counts by label
        node_query = """
            MATCH (n)
            RETURN labels(n) as labels, count(n) as count
        """
        nodes = graph.query(node_query)
        
        # Relationship counts by type
        rel_query = """
            MATCH ()-[r]->()
            RETURN type(r) as type, count(r) as count
        """
        rels = graph.query(rel_query)
        
        # Orphan nodes (no relationships)
        orphan_query = """
            MATCH (n)
            WHERE NOT (n)--()
            RETURN count(n) as orphans
        """
        orphans = graph.query(orphan_query)
        
        return {
            "nodes": {str(n["labels"]): n["count"] for n in nodes},
            "relationships": {r["type"]: r["count"] for r in rels},
            "orphan_nodes": orphans[0]["orphans"] if orphans else 0
        }
        
    except Exception as e:
        print(f"Stats error: {e}")
        return {"error": str(e)}


if __name__ == "__main__":
    # Test connection and show stats
    print("Testing Neo4j connection...")
    stats = get_graph_stats()
    print(f"Graph Statistics: {stats}")
