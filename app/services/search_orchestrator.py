import logging
from typing import List, Dict, Any, Tuple, Optional
from app.core.interfaces import ISessionRepository
from search_adapters.arxiv_adapter import ArxivAdapter
from search_adapters.semantic_scholar_adapter import SemanticScholarAdapter
from search_adapters.google_scholar_adapter import GoogleScholarAdapter
from search_adapters.scopus_adapter import ScopusAdapter

logger = logging.getLogger("scimind.services.search")

class SearchOrchestrator:
    """
    Orchestrates search query generation and multi-source execution.
    """
    def __init__(self, session_repo: ISessionRepository):
        self.repo = session_repo
        # In a full DIP implementation, these adapters would be injected as a list 
        # or via a factory that follows the ISearchAdapter interface.
        self.adapters = {
            "arxiv": ArxivAdapter(),
            "semantic_scholar": SemanticScholarAdapter(),
            "google_scholar": GoogleScholarAdapter(),
            "scopus": ScopusAdapter()
        }

    async def improve_questions(self, session_id: str, custom_questions: Optional[List[str]] = None):
        session = self.repo.get_by_id(session_id)
        if not session: raise ValueError("Session not found")
        
        from agents.question_improver_agent import improve_questions as ai_improve
        result = await ai_improve(
            questions=custom_questions or [], 
            research_topic=session["protocol"]["research_topic"]
        )
        return result

    async def generate_queries(self, session_id: str, active_sources: List[str]):
        session = self.repo.get_by_id(session_id)
        if not session: raise ValueError("Session not found")
        
        protocol = session["protocol"]
        questions = [q["question"] for q in protocol.get("research_questions", [])]
        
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
        self.repo.save(session_id, session)
        return queries_dict, result.terms.primary_terms

    async def execute_search(self, session_id: str, sources: List[str], max_results: int = 10):
        session = self.repo.get_by_id(session_id)
        if not session: raise ValueError("Session not found")
        
        protocol = session["protocol"]
        search_strategy = protocol.get("search_strategy", {})
        source_queries = {q.get("source"): q.get("query_string") for q in search_strategy.get("source_queries", [])}
        
        all_papers = []
        sources_searched = []
        
        for source in sources:
            if source in self.adapters:
                adapter = self.adapters[source]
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

        # De-duplication
        seen_titles = set()
        unique_papers = []
        for paper in all_papers:
            if paper.title.lower() not in seen_titles:
                seen_titles.add(paper.title.lower())
                unique_papers.append(paper)
        
        session["papers"] = [p.model_dump() for p in unique_papers]
        if "prisma" not in session: session["prisma"] = {}
        session["prisma"]["identification"] = {
            "name": "Identification",
            "count": len(unique_papers),
            "papers": [getattr(p, 'id', str(i)) for i, p in enumerate(unique_papers)]
        }
        session["step"] = "search_completed"
        self.repo.save(session_id, session)
        return unique_papers, sources_searched
