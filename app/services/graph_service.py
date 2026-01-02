import logging
from typing import List, Dict, Any, Optional
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_experimental.graph_transformers import LLMGraphTransformer
from app.repositories.graph_repository import graph_repo
from langchain_nvidia_ai_endpoints import ChatNVIDIA

logger = logging.getLogger("scimind.services.graph")

class GraphService:
    """
    Service Layer for Knowledge Graph generation and querying.
    Orchestrates extraction using LLMGraphTransformer and persistence via GraphRepository.
    """
    
    def __init__(self, transformer: Optional[LLMGraphTransformer] = None):
        self.transformer = transformer
        self.repo = graph_repo

    def _get_transformer(self) -> LLMGraphTransformer:
        if self.transformer is None:
            from agents.graph_agent import get_graph_transformer
            self.transformer = get_graph_transformer()
        return self.transformer

    async def process_paper(self, paper_data: dict, session_id: str) -> bool:
        """Extracts and stores graph data for a single paper."""
        title = paper_data.get('title', 'Unknown').strip()
        content = paper_data.get('content', '') or paper_data.get('abstract', '')
        
        if not content:
            logger.warning(f"No content to process for paper: {title}")
            return False
        
        # Check if paper already exists in this session
        paper_id = title.lower()
        existing = self.repo.graph.query("""
            MATCH (p:Paper {session_id: $session_id, id: $paper_id})
            RETURN count(p) as count
        """, {"session_id": session_id, "paper_id": paper_id})
        
        if existing and existing[0].get('count', 0) > 0:
            logger.info(f"Paper already indexed, skipping: {title}")
            return False
            
        try:
            # 1. Text Splitting
            text_splitter = RecursiveCharacterTextSplitter(chunk_size=2000, chunk_overlap=200)
            
            # Preparation of enriched text for better extraction
            full_text = f"""
PAPER TITLE: {title}
AUTHORS: {paper_data.get('authors', 'Unknown')}
YEAR: {paper_data.get('year', 'Unknown')}

EXTRACTION INSTRUCTIONS:
1. Identify key scientific entities: Methodologies, Algorithms, Findings, Metrics, Datasets, Concepts.
2. DO NOT create a Paper entity for the paper title itself - it already exists.
3. DO NOT create relationships where the paper references itself.
4. For EVERY entity, provide a brief 'description' property explaining its significance.
5. Use ONLY these relationship verbs from the allowed list:
   - PROPOSES: The paper proposes a method, theory, or algorithm.
   - USES_METHOD: The paper utilizes a specific method.
   - USES_ALGORITHM: The paper utilizes a specific algorithm.
   - EVALUATED_ON: The method is tested on a dataset or scenario.
   - COMPARED_TO: Comparison with baselines or other methods.
   - ACHIEVES_RESULT: Links to a finding or result.
   - ADDRESSES_PROBLEM: Links to the research problem.
   - HAS_LIMITATION: Links to a limitation or constraint.
   - BASED_ON_THEORY: Theoretical foundation.
   - OUTPERFORMS: Indicates superior performance.
   - CITES: Citation of another work.

RESEARCH CONTENT:
{content[:8000]}
"""
            documents = text_splitter.create_documents(
                texts=[full_text],
                metadatas=[{
                    "source": title,
                    "source_title": title,
                    "session_id": session_id,
                    "year": str(paper_data.get('year', '')),
                }]
            )
            
            # 2. LLM Extraction
            transformer = self._get_transformer()
            graph_documents = transformer.convert_to_graph_documents(documents)
            
            # 3. Persistence
            self.repo.manual_add_graph_documents(graph_documents, session_id=session_id, include_source=True)
            self.repo.add_paper_metadata(session_id, paper_data)
            self.repo.connect_entities_to_paper(session_id, title)
            
            logger.info(f"Successfully indexed graph for: {title}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to process paper {title}: {str(e)}", exc_info=True)
            return False

    async def finalize_session(self, session_id: str):
        """Perform cross-paper analysis (similarity) and cleanup."""
        self.repo.create_paper_similarity(session_id)
        self.repo.remove_orphan_nodes(session_id)

    async def query(self, session_id: str, nl_query: str) -> List[Dict[str, Any]]:
        """Natural language query to the graph (scoped to a session)."""
        return self.repo.query_graph(session_id, nl_query)

# Singleton instance
graph_service = GraphService()
