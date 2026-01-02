import logging
import asyncio
import os
import time
from datetime import datetime, timezone
from typing import Dict, Any, List
from app.core.interfaces import ISessionRepository
from app.schemas import ResearchState, Paper, SLRProtocol, DocumentArtifact

from app.utils.workflow_timing import merge_timings, write_timing_log

try:
    import logfire
except Exception:  # pragma: no cover
    logfire = None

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
            started_at = datetime.now(timezone.utc).isoformat()
            t0 = time.perf_counter()
            try:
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
                    graph_session_id=f"graph_{session_id}",
                    timings={
                        "session_id": session_id,
                        "started_at": started_at,
                        "started_at_epoch": time.time(),
                        "phases": {},
                    }
                )
                
                session["logs"].append("Ejecutando agentes: Screener -> Parser -> Graphiti -> Writer...")
                session["progress"] = 30
                self.repo.save(session_id, session)

                executor = create_execution_graph()
                if logfire:
                    with logfire.span("workflow.run_review", session_id=session_id):
                        final_state = await executor.ainvoke(initial_state.model_dump())
                else:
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

                # Timing summary log (only once PDF exists)
                try:
                    timings_existing = get_val(final_state, "timings", {}) or {}
                    total_seconds = round(time.perf_counter() - t0, 6)
                    ended_at = datetime.now(timezone.utc).isoformat()

                    pdf_path = ""
                    for d in session.get("documents", []):
                        if isinstance(d, dict) and d.get("type") == "pdf":
                            cand = d.get("path")
                            if cand and os.path.exists(cand):
                                pdf_path = cand
                                break

                    summary = merge_timings(
                        timings_existing,
                        {
                            "session_id": session_id,
                            "started_at": timings_existing.get("started_at") or started_at,
                            "ended_at": ended_at,
                            "total_seconds": total_seconds,
                            "pdf_path": pdf_path,
                            "pdf_exists": bool(pdf_path),
                        },
                    )

                    if pdf_path:
                        write_timing_log(session_id, summary, log_dir="logs")
                except Exception as te:
                    logger.warning(f"Failed to write timing log: {te}")
                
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
            except Exception as e:
                logger.error(f"Review generation failed: {e}", exc_info=True)
                # Best-effort timing log on error
                try:
                    total_seconds = round(time.perf_counter() - t0, 6)
                    ended_at = datetime.now(timezone.utc).isoformat()
                    write_timing_log(
                        session_id,
                        {
                            "session_id": session_id,
                            "started_at": started_at,
                            "ended_at": ended_at,
                            "total_seconds": total_seconds,
                            "status": "error",
                            "error": str(e),
                        },
                        log_dir="logs",
                    )
                except Exception:
                    pass
                # Reload session to ensure we have the latest state
                session = self.repo.get_by_id(session_id)
                if session:
                    session["logs"].append(f"Error crítico durante la generación: {str(e)}")
                    session["step"] = "error"
                    # We don't reset progress to 0, so user sees where it failed, or maybe set to -1? 
                    # Let's keep it as is or maybe 100 to indicate 'done' but with error? 
                    # Let's leave progress as is to show where it stopped.
                    self.repo.save(session_id, session)
                raise e
