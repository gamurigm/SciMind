import os
import itertools
from typing import Dict, Any, List, Optional
from langchain_community.graphs import Neo4jGraph
from neo4j import GraphDatabase
from datetime import datetime

class GraphRepository:
    """
    Repository Pattern for Neo4j Graph Interactions.
    Encapsulates all Cypher queries and database connection logic.
    """
    
    def __init__(self):
        self.uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
        self.user = os.getenv("NEO4J_USER", "neo4j")
        self.password = os.getenv("NEO4J_PASSWORD", "password")
        self._graph = None
        self._driver = None

    @property
    def graph(self) -> Neo4jGraph:
        if self._graph is None:
            self._graph = Neo4jGraph(
                url=self.uri,
                username=self.user,
                password=self.password,
                refresh_schema=False,
                enhanced_schema=False
            )
            # Disable refresh_schema as it requires APOC
            self._graph.refresh_schema = lambda: None
        return self._graph

    def get_driver(self):
        if self._driver is None:
            self._driver = GraphDatabase.driver(self.uri, auth=(self.user, self.password))
        return self._driver

    def create_fulltext_index(self):
        """Create fulltext index for efficient entity search."""
        driver = self.get_driver()
        try:
            with driver.session() as session:
                result = session.run("SHOW INDEXES")
                existing = [r["name"] for r in result]
                
                if "fulltext_entity_id" not in existing:
                    session.run("""
                        CREATE FULLTEXT INDEX `fulltext_entity_id` 
                        FOR (n:__Entity__) 
                        ON EACH [n.id]
                    """)
                    return True
        except Exception as e:
            print(f"Warning: Could not create fulltext index: {e}")
        return False

    def add_paper_metadata(self, session_id: str, paper_data: dict):
        """Add deterministic metadata relationships for a paper."""
        title = paper_data.get('title', 'Unknown Paper').strip()
        year = paper_data.get('year')
        authors = paper_data.get('authors', [])
        summary = paper_data.get("abstract") or paper_data.get("summary") or (paper_data.get("content", "")[:500] + "...")
        categories = paper_data.get('categories') or []
        
        if isinstance(authors, str):
            authors = [a.strip() for a in authors.split(',')]
        clean_authors = [a.strip() for a in authors if a and len(a.strip()) < 100]
        paper_id = title.lower()

        # 1. Paper Node
        self.graph.query("""
            MERGE (p:Paper {session_id: $session_id, id: $paper_id})
            SET p.title = $title,
                p.year = $year,
                p.summary = $summary,
                p.indexed_at = datetime(),
                p:__Entity__
        """, {
            "paper_id": paper_id, "title": title, "session_id": session_id,
            "year": str(year) if year else None, "summary": summary
        })

        # 2. Year Node
        if year:
            self.graph.query("""
                MATCH (p:Paper {session_id: $session_id, id: $paper_id})
                MERGE (y:Year {session_id: $session_id, id: $year})
                SET y.value = $year
                MERGE (p)-[:PUBLISHED_IN]->(y)
            """, {"paper_id": paper_id, "year": str(year), "session_id": session_id})

        # 3. Authors & Co-authors
        for author in clean_authors:
            self.graph.query("""
                MATCH (p:Paper {session_id: $session_id, id: $paper_id})
                MERGE (a:Author {session_id: $session_id, id: $author})
                SET a.name = $author, a.session_id = $session_id
                MERGE (p)-[:AUTHORED_BY]->(a)
            """, {"paper_id": paper_id, "author": author, "session_id": session_id})
        
        if len(clean_authors) > 1:
            for a1, a2 in itertools.combinations(clean_authors, 2):
                self.graph.query("""
                    MERGE (a1:Author {session_id: $session_id, id: $name1})
                    MERGE (a2:Author {session_id: $session_id, id: $name2})
                    MERGE (a1)-[:CO_AUTHORED_WITH]-(a2)
                """, {"name1": a1, "name2": a2, "session_id": session_id})

        # 4. Categories
        if isinstance(categories, str): categories = [categories]
        for cat in categories:
            if cat:
                self.graph.query("""
                    MATCH (p:Paper {session_id: $session_id, id: $paper_id})
                    MERGE (c:Category {session_id: $session_id, id: $cat})
                    SET c.name = $cat, c.session_id = $session_id
                    MERGE (p)-[:IN_CATEGORY]->(c)
                """, {"paper_id": paper_id, "cat": str(cat), "session_id": session_id})

    def manual_add_graph_documents(self, graph_documents, session_id: str, include_source: bool = False):
        """Add graph documents extracted by LLM, bypassing APOC."""
        for doc in graph_documents:
            effective_session_id = session_id
            if not effective_session_id and include_source and hasattr(doc, 'source'):
                try:
                    effective_session_id = (doc.source.metadata or {}).get("session_id")
                except Exception:
                    effective_session_id = session_id

            if not effective_session_id:
                # As a last resort, avoid writing unscoped data
                raise ValueError("session_id is required for graph persistence")

            # Add Nodes
            for node in doc.nodes:
                node_id = node.id.lower() if node.type == "Paper" else node.id
                self.graph.query(f"""
                    MERGE (n:`{node.type}` {{session_id: $session_id, id: $id}})
                    SET n:`__Entity__`
                    SET n += $properties
                    SET n.session_id = $session_id
                """, {"session_id": effective_session_id, "id": node_id, "properties": node.properties})
            
            # Add Relationships
            for rel in doc.relationships:
                s_id = rel.source.id.lower() if rel.source.type == "Paper" else rel.source.id
                t_id = rel.target.id.lower() if rel.target.type == "Paper" else rel.target.id
                self.graph.query(f"""
                    MATCH (s:`{rel.source.type}` {session_id: $session_id, id: $s_id})
                    MATCH (t:`{rel.target.type}` {session_id: $session_id, id: $t_id})
                    MERGE (s)-[r:`{rel.type}`]->(t)
                    SET r += $properties
                    SET r.session_id = $session_id
                """, {"session_id": effective_session_id, "s_id": s_id, "t_id": t_id, "properties": rel.properties})
            
            # Source Linking
            if include_source and hasattr(doc, 'source'):
                src = doc.source
                title = src.metadata.get("source_title", "Unknown")
                doc_id = src.metadata.get("source", title)
                self.graph.query("""
                    MERGE (d:Document {session_id: $session_id, id: $doc_id})
                    SET d.source = $source, d.session_id = $session_id
                """, {"doc_id": doc_id, "source": title, "session_id": effective_session_id})
                
                for node in doc.nodes:
                    self.graph.query(f"""
                        MATCH (d:Document {{session_id: $session_id, id: $doc_id}})
                        MATCH (n:`{node.type}` {{session_id: $session_id, id: $node_id}})
                        MERGE (d)-[:MENTIONS]->(n)
                    """, {"session_id": effective_session_id, "doc_id": doc_id, "node_id": (node.id.lower() if node.type == "Paper" else node.id)})

    def connect_entities_to_paper(self, session_id: str, title: str):
        """Connect all entities extracted from a document back to its Paper node."""
        paper_id = title.lower()
        self.graph.query("""
            MATCH (p:Paper {session_id: $session_id, id: $paper_id})
            MATCH (d:Document {session_id: $session_id})-[:MENTIONS]->(e:__Entity__ {session_id: $session_id})
            WHERE d.source CONTAINS $title OR d.id CONTAINS $title
            MERGE (p)-[:DISCUSSES]->(e)
        """, {"session_id": session_id, "paper_id": paper_id, "title": title})
        
        self.graph.query("""
            MATCH (p:Paper {session_id: $session_id, id: $paper_id})
            MATCH (e:__Entity__ {session_id: $session_id})
            WHERE e.source_title = $title
            MERGE (p)-[:EXTRACTS]->(e)
        """, {"session_id": session_id, "paper_id": paper_id, "title": title})

    def create_paper_similarity(self, session_id: str):
        """Link papers together based on common entities."""
        self.graph.query("""
            MATCH (p1:Paper {session_id: $session_id})-[:DISCUSSES|EXTRACTS]->(common)<-[:DISCUSSES|EXTRACTS]-(p2:Paper {session_id: $session_id})
            WHERE p1 <> p2
            WITH p1, p2, count(common) as shared
            MERGE (p1)-[r:RELATED_TO]-(p2)
            SET r.shared_entities = shared,
                r.session_id = $session_id
        """, {"session_id": session_id})

    def query_graph(self, session_id: str, query: str) -> List[Dict[str, Any]]:
        """Semantic hybrid query scoped to a session."""
        return self.graph.query("""
            CALL db.index.fulltext.queryNodes('fulltext_entity_id', $query, {limit: 50})
            YIELD node, score
            WHERE node.session_id = $session_id
            MATCH (node)-[r]-(related)
            WHERE related.session_id = $session_id
            RETURN node.id as entity, type(r) as relationship, related.id as related_entity, score
            LIMIT 50
        """, {"session_id": session_id, "query": query})

    def clear_session(self, session_id: str):
        """Wipe session data."""
        self.graph.query("MATCH (n {session_id: $session_id}) DETACH DELETE n", {"session_id": session_id})

    def get_stats(self) -> Dict[str, Any]:
        """Database inspection."""
        nodes = self.graph.query("MATCH (n) RETURN labels(n) as labels, count(n) as count")
        rels = self.graph.query("MATCH ()-[r]->() RETURN type(r) as type, count(r) as count")
        orphans = self.graph.query("MATCH (n) WHERE NOT (n)--() RETURN count(n) as orphans")
        return {
            "nodes": {str(n["labels"]): n["count"] for n in nodes},
            "relationships": {r["type"]: r["count"] for r in rels},
            "orphan_nodes": orphans[0]["orphans"] if orphans else 0
        }

# Singleton instance
graph_repo = GraphRepository()
