from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional
from pydantic import BaseModel, Field
from app.core.dependencies import get_search_orchestrator, get_review_service
from app.services.search_orchestrator import SearchOrchestrator
from app.services.review_service import ReviewService

router = APIRouter(prefix="/api", tags=["Search & AI"])

# --- Request/Response Models ---

class ImproveQuestionsRequest(BaseModel):
    session_id: str
    questions: List[str] = []

class GenerateSearchQueryRequest(BaseModel):
    session_id: str
    active_sources: List[str] = ["arxiv", "semantic_scholar"]

class SearchRequest(BaseModel):
    session_id: str
    sources: List[str] = ["arxiv"]
    max_results_per_source: int = 10

# --- Endpoints ---

@router.post("/improve-questions")
async def improve_questions(
    request: ImproveQuestionsRequest,
    service: SearchOrchestrator = Depends(get_search_orchestrator)
):
    """Suggest improvements for research questions using AI."""
    try:
        result = await service.improve_questions(request.session_id, request.questions)
        return {
            "session_id": request.session_id,
            "original_questions": request.questions or [],
            "improved_questions": [q.model_dump() for q in result.improved_questions],
            "suggested_secondary": result.suggested_secondary_questions
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/generate-search-query")
async def generate_search_queries(
    request: GenerateSearchQueryRequest,
    service: SearchOrchestrator = Depends(get_search_orchestrator)
):
    """Generate optimized search queries for academic sources."""
    try:
        queries, terms = await service.generate_queries(request.session_id, request.active_sources)
        return {
            "session_id": request.session_id,
            "primary_terms": terms,
            "queries": queries
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/search")
async def execute_search(
    request: SearchRequest,
    service: SearchOrchestrator = Depends(get_search_orchestrator)
):
    """Execute multi-source academic search."""
    try:
        papers, sources = await service.execute_search(
            request.session_id, 
            request.sources, 
            request.max_results_per_source
        )
        return {
            "session_id": request.session_id,
            "papers_found": len(papers),
            "papers": [p.model_dump() for p in papers],
            "sources_searched": sources
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
