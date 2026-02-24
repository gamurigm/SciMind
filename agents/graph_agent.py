"""
Graph Agent - LangChain LLMGraphTransformer Integration for SciMind
Refactored to use Repository, Service, and Factory patterns.
"""
import asyncio
import uuid
import logging
import time
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from app.services.graph_service import graph_service
from app.repositories.graph_repository import graph_repo
from app.utils.workflow_timing import merge_timings

try:
    import logfire
except Exception:  # pragma: no cover
    logfire = None

logger = logging.getLogger("scimind.agents.graph")

async def graph_node(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    LangGraph node that processes approved papers and adds them to the knowledge graph.
    Delegates logic to GraphService.
    """
    logger.info("GRAPH AGENT: Building Knowledge Graph")

    phase = "graph_builder"
    started_at = datetime.now(timezone.utc).isoformat()
    t0 = time.perf_counter()
    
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
    
    # Deduplicate papers by title (case-insensitive)
    seen_titles = set()
    unique_papers = []
    for paper in approved_papers:
        title_lower = paper.get("title", "").strip().lower()
        if title_lower and title_lower not in seen_titles:
            seen_titles.add(title_lower)
            unique_papers.append(paper)
        else:
            logger.warning(f"Skipping duplicate paper: {paper.get('title', 'Unknown')}")
    
    approved_papers = unique_papers
    
    if not approved_papers:
        logger.info("No approved papers with content found.")
        ended_at = datetime.now(timezone.utc).isoformat()
        dt = round(time.perf_counter() - t0, 6)
        timings_existing = (state.get("timings") or {}) if isinstance(state, dict) else (getattr(state, "timings", {}) or {})
        timings = merge_timings(
            timings_existing,
            {
                "phases": {
                    phase: {
                        "started_at": started_at,
                        "ended_at": ended_at,
                        "seconds": dt,
                        "skipped": True,
                        "papers_indexed": 0,
                        "papers_total": 0,
                    }
                }
            },
        )
        return {"current_step": "write", "timings": timings}
    
    session_id = session_id or f"research_{uuid.uuid4().hex[:8]}"
    logger.info(f"Processing {len(approved_papers)} papers in PARALLEL (Session: {session_id})")
    
    try:
        if logfire:
            with logfire.span("workflow.phase", phase=phase, session_id=session_id):
                graph_repo.create_fulltext_index()

                # Parallel Processing with Semaphore
                # "10 threads" effectively - sliding window of 10 concurrent requests
                semaphore = asyncio.Semaphore(10)

                async def process_single_paper(p):
                    async with semaphore:
                        return await graph_service.process_paper(p, session_id)

                tasks = [process_single_paper(paper) for paper in approved_papers]
                results = await asyncio.gather(*tasks, return_exceptions=True)
                
                # Count successes (True results)
                success_count = sum(1 for r in results if r is True)

                # Finalize
                await graph_service.finalize_session(session_id)
        else:
            graph_repo.create_fulltext_index()
            
            # Parallel Processing with Semaphore
            semaphore = asyncio.Semaphore(10) 

            async def process_single_paper(p):
                async with semaphore:
                    return await graph_service.process_paper(p, session_id)

            tasks = [process_single_paper(paper) for paper in approved_papers]
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            success_count = sum(1 for r in results if r is True)

            await graph_service.finalize_session(session_id)
        
        logger.info(f"Knowledge Graph Complete: {success_count}/{len(approved_papers)} papers indexed")
        
        ended_at = datetime.now(timezone.utc).isoformat()
        dt = round(time.perf_counter() - t0, 6)
        timings_existing = (state.get("timings") or {}) if isinstance(state, dict) else (getattr(state, "timings", {}) or {})
        timings = merge_timings(
            timings_existing,
            {
                "phases": {
                    phase: {
                        "started_at": started_at,
                        "ended_at": ended_at,
                        "seconds": dt,
                        "papers_total": len(approved_papers),
                        "papers_indexed": success_count,
                    }
                }
            },
        )

        return {
            "graph_session_id": session_id,
            "current_step": "write",
            "reasoning_traces": reasoning_traces + [
                f"Graph Agent: Added {success_count}/{len(approved_papers)} papers to knowledge graph (Parallel x10)"
            ],
            "timings": timings
        }
        
    except Exception as e:
        logger.error(f"Graph construction error: {e}", exc_info=True)
        ended_at = datetime.now(timezone.utc).isoformat()
        dt = round(time.perf_counter() - t0, 6)
        timings_existing = (state.get("timings") or {}) if isinstance(state, dict) else (getattr(state, "timings", {}) or {})
        timings = merge_timings(
            timings_existing,
            {
                "phases": {
                    phase: {
                        "started_at": started_at,
                        "ended_at": ended_at,
                        "seconds": dt,
                        "error": str(e),
                    }
                }
            },
        )
        return {
            "graph_session_id": session_id,
            "current_step": "write",
            "reasoning_traces": reasoning_traces + [f"Graph Agent Error: {str(e)}"]
            ,
            "timings": timings
        }

async def query_graph(session_id: str, query: str) -> List[Dict[str, Any]]:
    """Public query interface (delegates to Service)."""
    return await graph_service.query(session_id, query)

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

def get_neo4j_graph():
    """Helper for testing to get the underlying Neo4jGraph connection."""
    return graph_repo.graph
