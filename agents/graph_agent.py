"""
Graph Agent - LangChain LLMGraphTransformer Integration for SciMind
Refactored to use Repository, Service, and Factory patterns.
"""
import uuid
import logging
from typing import Dict, Any, List, Optional
from app.services.graph_service import graph_service
from app.repositories.graph_repository import graph_repo

logger = logging.getLogger("scimind.agents.graph")

async def graph_node(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    LangGraph node that processes approved papers and adds them to the knowledge graph.
    Delegates logic to GraphService.
    """
    logger.info("GRAPH AGENT: Building Knowledge Graph")
    
    # Extract state safely
    papers = state.get("papers", []) if isinstance(state, dict) else getattr(state, "papers", [])
    session_id = state.get("graph_session_id") if isinstance(state, dict) else getattr(state, "graph_session_id", None)
    reasoning_traces = state.get("reasoning_traces", []) if isinstance(state, dict) else getattr(state, "reasoning_traces", [])
    
    # Filter approved papers
    papers_dict = [p.model_dump() if hasattr(p, 'model_dump') else p for p in papers]
    approved_papers = [
        p for p in papers_dict 
        if p.get("status") == "approved" and (p.get("content") or p.get("abstract"))
    ]
    
    if not approved_papers:
        logger.info("No approved papers with content found.")
        return {"current_step": "write"}
    
    session_id = session_id or f"research_{uuid.uuid4().hex[:8]}"
    logger.info(f"Processing {len(approved_papers)} papers (Session: {session_id})")
    
    try:
        # 1. Initialize DB infrastructure
        graph_repo.create_fulltext_index()
        
        # 2. Process each paper (via Service)
        success_count = 0
        for i, paper in enumerate(approved_papers, 1):
            if await graph_service.process_paper(paper, session_id):
                success_count += 1
        
        # 3. Finalize session analysis
        await graph_service.finalize_session(session_id)
        
        logger.info(f"Knowledge Graph Complete: {success_count}/{len(approved_papers)} papers indexed")
        
        return {
            "graph_session_id": session_id,
            "current_step": "write",
            "reasoning_traces": reasoning_traces + [
                f"Graph Agent: Added {success_count}/{len(approved_papers)} papers to knowledge graph"
            ]
        }
        
    except Exception as e:
        logger.error(f"Graph construction error: {e}", exc_info=True)
        return {
            "graph_session_id": session_id,
            "current_step": "write",
            "reasoning_traces": reasoning_traces + [f"Graph Agent Error: {str(e)}"]
        }

async def query_graph(session_id: str, query: str) -> List[Dict[str, Any]]:
    """Public query interface (delegates to Service)."""
    return await graph_service.query(query)

# Compatibility aliases/helpers
def get_graph_transformer():
    from app.core.model_factory import ModelFactory
    return ModelFactory.get_graph_transformer()

def get_nvidia_llm(temperature: float = 0.1):
    from app.core.model_factory import ModelFactory
    return ModelFactory.get_nvidia_chat(temperature=temperature)

def clear_session(session_id: str):
    graph_repo.clear_session(session_id)

def get_graph_stats():
    return graph_repo.get_stats()
