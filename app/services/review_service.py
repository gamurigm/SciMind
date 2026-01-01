import logging
import asyncio
from typing import Dict, Any, List
from app.core.interfaces import ISessionRepository
from app.schemas import ResearchState, Paper, SLRProtocol, DocumentArtifact

logger = logging.getLogger("scimind.services.review")

class ReviewService:
    """
    Orchestrator for the scientific review process (LangGraph).
    Manages concurrency and coordinates agent execution.
    """
    def __init__(self, session_repo: ISessionRepository, generation_lock: asyncio.Lock):
        self.repo = session_repo
        self.lock = generation_lock

    async def run_review(self, session_id: str) -> Dict[str, Any]:
        if self.lock.locked():
            raise ValueError("SciMind is currently performing a review generation.")
            
        async with self.lock:
            session = self.repo.get_by_id(session_id)
            if not session: raise ValueError("Session not found")
            
            protocol = session["protocol"]
            papers = session.get("papers", [])
            
            if not papers:
                raise ValueError("No papers found to process.")
            
            session["logs"].append("Iniciando flujo de trabajo con LangGraph (v3)...")
            session["progress"] = 10
            self.repo.save(session_id, session)

            from app.core import create_execution_graph
            
            initial_state = ResearchState(
                query=protocol["research_topic"],
                papers=[Paper(**p) for p in papers],
                protocol=SLRProtocol(**protocol),
                current_step="screener",
                graph_session_id=f"graph_{session_id}"
            )
            
            session["logs"].append("Ejecutando agentes: Screener -> Parser -> Graphiti -> Writer...")
            session["progress"] = 30
            self.repo.save(session_id, session)

            executor = create_execution_graph()
            final_state = await executor.ainvoke(initial_state.model_dump())
            
            def get_val(state, key, default=None):
                return state.get(key, default) if isinstance(state, dict) else getattr(state, key, default)

            final_papers = get_val(final_state, "papers", papers)
            session["papers"] = [p.model_dump() if hasattr(p, 'model_dump') else p for p in final_papers]
            session["result_synthesis"] = get_val(final_state, "result_synthesis", "")
            
            # Documents & Artifacts
            raw_docs = get_val(final_state, "documents", [])
            raw_artifacts = get_val(final_state, "artifacts", [])
            session["documents"] = [d.model_dump() if hasattr(d, "model_dump") else d for d in raw_docs]
            session["artifacts"] = [a.model_dump() if hasattr(a, "model_dump") else a for a in raw_artifacts]
            
            session["logs"].append("Procesamiento completado y reporte generado.")
            session["step"] = "graph_completed"
            session["progress"] = 100
            self.repo.save(session_id, session)
            
            return {
                "status": "completed",
                "papers_processed": len(final_papers),
                "graph_session_id": get_val(final_state, "graph_session_id"),
                "result_synthesis": session["result_synthesis"]
            }
