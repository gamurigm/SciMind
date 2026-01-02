import uuid
import logging
import os
import time
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional, Tuple
from app.repositories.session_repository import session_repo
from app.schemas import (
    SLRProtocol, ResearchQuestion, Paper, PRISMAMatrix, 
    SearchSource, ResearchState, PaperStatus
)

from app.utils.workflow_timing import merge_timings, write_timing_log

try:
    import logfire
except Exception:  # pragma: no cover
    logfire = None

logger = logging.getLogger("scimind.service")

class ResearchService:
    """
    Service Layer Pattern for SciMind.
    Encapsulates core business logic and orchestrates between repository and agents.
    """
    
    def __init__(self):
        import asyncio
        self._generation_lock = asyncio.Lock()

    async def create_protocol(
        self,
        research_topic: str, 
        initial_questions: List[str], 
        research_title: str = "",
        date_range: Optional[List[int]] = None
    ) -> Tuple[str, SLRProtocol, str]:
        """Creates a new SLR protocol and initializes a session."""
        
        # Prevent starting new protocol if generation is running
        if self._generation_lock.locked():
            raise ValueError("SciMind is currently performing a review generation. Please wait for it to finish.")

        # Check for existing session
        existing_sid = session_repo.find_by_topic(research_topic)
        if existing_sid:
            session = session_repo.get_by_id(existing_sid)
            return existing_sid, SLRProtocol(**session["protocol"]), "loaded_from_cache"

        # Initialize new session
        session_id = f"slr_{uuid.uuid4().hex[:8]}"
        
        questions = [
            ResearchQuestion(
                id=f"RQ{i+1}",
                question=q,
                question_type="primary" if i == 0 else "secondary"
            )
            for i, q in enumerate(initial_questions)
        ]
        
        protocol = SLRProtocol(
            research_topic=research_topic,
            research_title=research_title or f"SLR: {research_topic}",
            research_questions=questions,
            date_range=tuple(date_range) if date_range else (2020, 2025)
        )
        
        session_data = {
            "protocol": protocol.model_dump(),
            "papers": [],
            "prisma": PRISMAMatrix().model_dump(),
            "step": "protocol_definition",
            "logs": ["Sesión iniciada.", "Protocolo de investigación creado."],
            "progress": 5
        }
        
        session_repo.save(session_id, session_data)
        return session_id, protocol, "created"

    @staticmethod
    def get_session_state(session_id: str) -> Dict[str, Any]:
        """Retrieves the current state of a session."""
        session = session_repo.get_by_id(session_id)
        if not session:
            raise ValueError("Session not found")
        return session

    @staticmethod
    def update_criteria(
        session_id: str, 
        inclusion: Optional[List[dict]] = None,
        exclusion: Optional[List[dict]] = None,
        quality: Optional[List[dict]] = None
    ) -> bool:
        """Updates the inclusion/exclusion/quality criteria for a session."""
        session = session_repo.get_by_id(session_id)
        if not session: return False
        
        protocol = session["protocol"]
        if inclusion is not None:
            protocol["criteria"]["inclusion"] = inclusion
        if exclusion is not None:
            protocol["criteria"]["exclusion"] = exclusion
        if quality is not None:
            protocol["quality_criteria"]["criteria"] = quality
            
        session["protocol"] = protocol
        session["step"] = "criteria_defined"
        session_repo.save(session_id, session)
        return True

    async def improve_questions(self, session_id: str, custom_questions: Optional[List[str]] = None):
        """Orchestrates the AI-powered improvement of research questions."""
        session = session_repo.get_by_id(session_id)
        if not session: raise ValueError("Session not found")
        
        protocol = session["protocol"]
        questions = custom_questions or [q["question"] for q in protocol.get("research_questions", [])] or [protocol["research_topic"]]
        
        session["logs"].append("Analizando preguntas con PICOC (NVIDIA NIM)...")
        session["progress"] = 20
        session_repo.save(session_id, session)
        
        from agents.question_improver_agent import improve_questions as ai_improve
        result = await ai_improve(questions=questions, research_topic=protocol["research_topic"])
        
        session["logs"].append("Mejora de preguntas completada.")
        session["progress"] = 40
        session_repo.save(session_id, session)
        return result

    async def generate_search_queries(self, session_id: str, active_sources: List[str]):
        """Generates optimized search queries for different academic sources."""
        session = session_repo.get_by_id(session_id)
        if not session: raise ValueError("Session not found")
        
        protocol = session["protocol"]
        questions = [q["question"] for q in protocol.get("research_questions", [])]
        
        session["logs"].append("Generando términos de búsqueda para múltiples fuentes...")
        session["progress"] = 50
        session_repo.save(session_id, session)
        
        from agents.search_query_generator_agent import generate_search_queries as ai_generate
        result = await ai_generate(
            research_topic=protocol["research_topic"],
            research_questions=questions,
            active_sources=active_sources,
            date_range=tuple(protocol.get("date_range", [2020, 2025]))
        )
        
        queries_dict = [q.model_dump() for q in result.queries]
        protocol["search_strategy"] = {
            "primary_terms": result.terms.primary_terms,
            "synonyms": result.terms.synonyms,
            "boolean_query": result.base_boolean_query,
            "source_queries": queries_dict
        }
        
        session["protocol"] = protocol
        session["logs"].append("Términos de búsqueda generados con éxito.")
        session["progress"] = 70
        session_repo.save(session_id, session)
        return queries_dict, result.terms.primary_terms

    async def execute_search(self, session_id: str, sources: List[str], max_results: int = 10):
        """Executes the search across selected sources."""
        if self._generation_lock.locked():
             raise ValueError("SciMind is currently performing a review generation. Cannot execute search.")
             
        session = session_repo.get_by_id(session_id)
        if not session: raise ValueError("Session not found")
        
        protocol = session["protocol"]
        search_strategy = protocol.get("search_strategy", {})
        source_queries = {q.get("source"): q.get("query_string") for q in search_strategy.get("source_queries", [])}
        
        all_papers = []
        sources_searched = []
        
        from search_adapters.arxiv_adapter import ArxivAdapter
        from search_adapters.semantic_scholar_adapter import SemanticScholarAdapter
        from search_adapters.google_scholar_adapter import GoogleScholarAdapter
        from search_adapters.scopus_adapter import ScopusAdapter
        
        adapters = {
            "arxiv": ArxivAdapter(),
            "semantic_scholar": SemanticScholarAdapter(),
            "google_scholar": GoogleScholarAdapter(),
            "scopus": ScopusAdapter()
        }
        
        for source in sources:
            if source in adapters:
                adapter = adapters[source]
                query = source_queries.get(source) or protocol["research_topic"]
                try:
                    papers = await adapter.search(
                        query=query, 
                        max_results=max_results,
                        date_range=tuple(protocol.get("date_range", [2015, 2025]))
                    )
                    if papers:
                        all_papers.extend(papers)
                        sources_searched.append(source)
                except Exception as e:
                    logger.error(f"Search error for {source}: {e}")

        # Basic de-duplication
        seen_titles = set()
        unique_papers = []
        for paper in all_papers:
            if paper.title.lower() not in seen_titles:
                seen_titles.add(paper.title.lower())
                unique_papers.append(paper)
        
        session["papers"] = [p.model_dump() for p in unique_papers]
        session["prisma"]["identification"] = {
            "name": "Identification",
            "count": len(unique_papers),
            "papers": [p.id for p in unique_papers]
        }
        session["step"] = "search_completed"
        session_repo.save(session_id, session)
        return unique_papers, sources_searched

    async def generate_knowledge_graph(self, session_id: str):
        """Triggers the full execution graph (LangGraph) for knowledge synthesis."""
        
        # Concurrency Check
        if self._generation_lock.locked():
             raise ValueError("A graph generation process is already running. Please wait.")
             
        async with self._generation_lock:
            started_at = datetime.now(timezone.utc).isoformat()
            t0 = time.perf_counter()
            try:
                session = session_repo.get_by_id(session_id)
                if not session: raise ValueError("Session not found")
            
            protocol = session["protocol"]
            papers = session.get("papers", [])
            
            if not papers:
                raise ValueError("No papers found to process. Run search first.")
            
            from app.core import create_execution_graph
            from agents.writer_agent import writer_node
            
            # Initialize ResearchState for LangGraph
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
            
            session["logs"].append("Iniciando flujo de trabajo con LangGraph...")
            session["progress"] = 15
            logger.info("Saving session before graph execution...")
            session_repo.save(session_id, session)
            
            logger.info("Creating execution graph...")
            executor = create_execution_graph()
            session["logs"].append("Ejecutando agentes: Screener -> Parser -> Graphiti -> Writer...")
            session["progress"] = 30
            logger.info("Saving session before ainvoke...")
            session_repo.save(session_id, session)
            
            # Execute graph
            logger.info("Starting ainvoke...")
            if logfire:
                with logfire.span("workflow.generate_knowledge_graph", session_id=session_id):
                    final_state = await executor.ainvoke(initial_state.model_dump())
            else:
                final_state = await executor.ainvoke(initial_state.model_dump())
            logger.info("ainvoke finished.")
            
            # Helper to get values from state
            def get_state_val(state, key, default=None):
                if isinstance(state, dict): return state.get(key, default)
                return getattr(state, key, default)

            # Update session
            final_papers = get_state_val(final_state, "papers", papers)
            session["papers"] = [p.model_dump() if not isinstance(p, dict) else p for p in final_papers]
            session["step"] = "graph_completed"
            
            synthesis = get_state_val(final_state, "result_synthesis", "")
            session["result_synthesis"] = synthesis
            
            # PERSIST DOCUMENTS AND ARTIFACTS (Fix Serialization)
            raw_docs = get_state_val(final_state, "documents", [])
            raw_artifacts = get_state_val(final_state, "artifacts", [])
            
            session["documents"] = [d.model_dump() if hasattr(d, "model_dump") else d for d in raw_docs]
            session["artifacts"] = [a.model_dump() if hasattr(a, "model_dump") else a for a in raw_artifacts]

            # Timing summary log (only once PDF exists)
            try:
                timings_existing = get_state_val(final_state, "timings", {}) or {}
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
            session["progress"] = 100
            session_repo.save(session_id, session)
            
            # Find latest PDF
            import glob
            import os
            pdf_files = glob.glob(os.path.join("outputs", f"SLR_Report_{session_id}_*.pdf"))
            pdf_filename = os.path.basename(max(pdf_files, key=os.path.getctime)) if pdf_files else None
            
                return {
                    "status": "completed",
                    "graph_session_id": get_state_val(final_state, "graph_session_id"),
                    "papers_processed": len(final_papers),
                    "result_synthesis": synthesis,
                    "pdf_filename": pdf_filename
                }
            except Exception as e:
                logger.error(f"Graph generation failed: {e}", exc_info=True)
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
                raise

# Global instance
research_service = ResearchService()
