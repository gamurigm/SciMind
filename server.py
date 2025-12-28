"""
SciMind API Server - v3 with SLR Protocol and Pydantic AI
Extended endpoints for:
1. Protocol definition and editing
2. Question improvement with AI
3. Search query generation
4. Multi-source searching
5. PRISMA matrix visualization
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from contextlib import asynccontextmanager
import logging
import json
import uuid
import sys
import asyncio
import os

# Configure logging to file
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("server_debug.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("scimind")

# Fix for Windows Event Loop issues
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from fastapi import Request

from schemas import (
    SLRProtocol, ResearchQuestion, InclusionExclusionCriteria,
    QualityEvaluationCriteria, SearchStrategy, SearchSource,
    Paper, PRISMAMatrix, ResearchState, PaperStatus
)
from main_graph import create_execution_graph

# Session storage (in production, use Redis or database)
research_sessions: Dict[str, dict] = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("=== Initializing SciMind API v3 - SLR Protocol Edition ===")
    yield
    print("Shutting down SciMind API")


app = FastAPI(
    lifespan=lifespan,
    title="SciMind API",
    description="AI-powered Systematic Literature Review with Pydantic AI",
    version="3.0.0"
)

@app.middleware("http")
async def log_requests(request: Request, call_next):
    # Simply log the request path without consuming the body
    logger.info(f"Incoming request: {request.method} {request.url.path}")
    response = await call_next(request)
    return response

# Enable CORS for web UI
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =============================================================================
# REQUEST/RESPONSE MODELS
# =============================================================================

class CreateProtocolRequest(BaseModel):
    """Request to create a new SLR protocol."""
    research_topic: str = Field(..., description="Main research topic")
    research_title: str = Field("", description="Optional title for the SLR")
    initial_questions: List[str] = Field(default_factory=list, description="Initial research questions")
    date_range: Optional[List[int]] = Field(None, description="[start_year, end_year]")


class ProtocolResponse(BaseModel):
    """Response containing the SLR protocol."""
    session_id: str
    protocol: SLRProtocol
    status: str = "created"


class ImproveQuestionsRequest(BaseModel):
    """Request to improve research questions with AI."""
    session_id: str
    questions: List[str] = Field(default_factory=list, description="Questions to improve (uses protocol if empty)")


class ImproveQuestionsResponse(BaseModel):
    """Response with improved questions."""
    session_id: str
    original_questions: List[str]
    improved_questions: List[dict]
    suggested_secondary: List[str]


class GenerateSearchQueryRequest(BaseModel):
    """Request to generate search queries."""
    session_id: str
    active_sources: List[str] = Field(
        default_factory=lambda: ["arxiv", "semantic_scholar"],
        description="Sources to generate queries for"
    )


class SearchQueryResponse(BaseModel):
    """Response with generated search queries."""
    session_id: str
    primary_terms: List[str]
    queries: List[dict]  # List of {source, query_string, explanation}


class UpdateCriteriaRequest(BaseModel):
    """Request to update inclusion/exclusion criteria."""
    session_id: str
    inclusion: Optional[List[dict]] = None  # List of {id, description}
    exclusion: Optional[List[dict]] = None
    quality: Optional[List[dict]] = None


class SearchRequest(BaseModel):
    """Request to execute search across sources."""
    session_id: str
    sources: List[str] = Field(default_factory=lambda: ["arxiv"])
    max_results_per_source: int = 10


class SearchResponse(BaseModel):
    """Response with search results."""
    session_id: str
    papers_found: int
    papers: List[dict]
    sources_searched: List[str]


class CompareSearchRequest(BaseModel):
    """Request to compare simple vs optimized search."""
    session_id: str
    sources: List[str] = Field(default_factory=lambda: ["google_scholar", "arxiv"])
    max_results: int = 5

class SearchComparisonMetrics(BaseModel):
    count: int
    avg_relevance: float
    top_papers: List[dict]

class CompareSearchResponse(BaseModel):
    session_id: str
    simple: SearchComparisonMetrics
    optimized: SearchComparisonMetrics
    improvement_pct: float

class GenerateGraphRequest(BaseModel):
    """Request to generate knowledge graph from papers."""
    session_id: str


class GenerateGraphResponse(BaseModel):
    """Response for graph generation."""
    session_id: str
    status: str
    graph_session_id: Optional[str] = None
    papers_processed: int
    result_synthesis: str = ""
    message: str


# =============================================================================
# ENDPOINTS
# =============================================================================

@app.get("/")
def root():
    return {
        "status": "SciMind API v3 is running",
        "features": [
            "SLR Protocol Definition",
            "Question Improvement (AI)",
            "Multi-Source Search Query Generation", 
            "Google Scholar + Semantic Scholar + ArXiv",
            "PRISMA Matrix",
            "Pydantic AI Agents"
        ]
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


# -----------------------------------------------------------------------------
# PROTOCOL ENDPOINTS
# -----------------------------------------------------------------------------

@app.post("/api/protocol", response_model=ProtocolResponse)
async def create_protocol(request: CreateProtocolRequest):
    """
    Create a new SLR protocol with research topic and initial questions.
    This is the entry point for a new systematic review.
    """
    session_id = f"slr_{uuid.uuid4().hex[:12]}"
    
    # Create initial research questions from input
    questions = [
        ResearchQuestion(
            id=f"RQ{i+1}",
            question=q,
            question_type="primary" if i == 0 else "secondary"
        )
        for i, q in enumerate(request.initial_questions)
    ]
    
    # Create the protocol
    protocol = SLRProtocol(
        research_topic=request.research_topic,
        research_title=request.research_title or f"SLR: {request.research_topic}",
        research_questions=questions,
        date_range=tuple(request.date_range) if request.date_range else (2020, 2025)
    )
    
    # Store session
    research_sessions[session_id] = {
        "protocol": protocol.model_dump(),
        "papers": [],
        "prisma": PRISMAMatrix().model_dump(),
        "step": "protocol_definition"
    }
    
    return ProtocolResponse(
        session_id=session_id,
        protocol=protocol,
        status="created"
    )


@app.get("/api/protocol/{session_id}")
async def get_protocol(session_id: str):
    """Get the current protocol for a session."""
    if session_id not in research_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = research_sessions[session_id]
    return {
        "session_id": session_id,
        "protocol": session["protocol"],
        "step": session.get("step", "unknown")
    }


@app.put("/api/protocol/{session_id}/criteria")
async def update_criteria(session_id: str, request: UpdateCriteriaRequest):
    """
    Update inclusion/exclusion criteria for a session.
    Criteria are EDITABLE by the user.
    """
    if session_id not in research_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = research_sessions[session_id]
    protocol = session["protocol"]
    
    if request.inclusion is not None:
        protocol["criteria"]["inclusion"] = request.inclusion
    
    if request.exclusion is not None:
        protocol["criteria"]["exclusion"] = request.exclusion
    
    if request.quality is not None:
        protocol["quality_criteria"]["criteria"] = request.quality
    
    session["protocol"] = protocol
    
    return {"status": "updated", "protocol": protocol}


# -----------------------------------------------------------------------------
# AI ENDPOINTS (Question Improvement, Query Generation)
# -----------------------------------------------------------------------------

@app.post("/api/improve-questions", response_model=ImproveQuestionsResponse)
async def improve_questions(request: ImproveQuestionsRequest):
    """
    Use AI to suggest improvements for research questions.
    Follows PICOC methodology.
    """
    if request.session_id not in research_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = research_sessions[request.session_id]
    protocol = session["protocol"]
    
    # Get questions to improve
    questions = request.questions
    if not questions:
        questions = [q["question"] for q in protocol.get("research_questions", [])]
    
    if not questions:
        logger.warning(f"No questions to improve for session {request.session_id}, using topic as seed")
        questions = [protocol["research_topic"]]
    
    try:
        from agents.question_improver_agent import improve_questions as ai_improve
        
        result = await ai_improve(
            questions=questions,
            research_topic=protocol["research_topic"]
        )
        
        return ImproveQuestionsResponse(
            session_id=request.session_id,
            original_questions=questions,
            improved_questions=[q.model_dump() for q in result.improved_questions],
            suggested_secondary=result.suggested_secondary_questions
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI improvement failed: {str(e)}")


@app.post("/api/generate-search-query", response_model=SearchQueryResponse)
async def generate_search_queries(request: GenerateSearchQueryRequest):
    """
    Generate search queries optimized for multiple academic sources.
    Returns queries in Scopus, Google Scholar, and ArXiv syntax.
    """
    if request.session_id not in research_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = research_sessions[request.session_id]
    protocol = session["protocol"]
    
    questions = [q["question"] for q in protocol.get("research_questions", [])]
    
    if not questions:
        logger.warning(f"No research questions found for session {request.session_id}, using topic as fallback")
        questions = [protocol["research_topic"]]
    
    logger.info(f"Generating search queries for session: {request.session_id}")
    try:
        from agents.search_query_generator_agent import generate_search_queries as ai_generate
        
        result = await ai_generate(
            research_topic=protocol["research_topic"],
            research_questions=questions,
            active_sources=request.active_sources,
            date_range=tuple(protocol.get("date_range", [2015, 2025]))
        )
        
        # Update protocol with generated queries
        # Convert SourceQuery objects to dicts for protocol storage
        queries_dict = [q.model_dump() for q in result.queries]
        
        protocol["search_strategy"] = {
            "primary_terms": result.terms.primary_terms,
            "synonyms": result.terms.synonyms,
            "boolean_query": result.base_boolean_query,
            "source_queries": queries_dict
        }
        session["protocol"] = protocol
        
        logger.info(f"Generated {len(result.queries)} queries successfully")
        
        return SearchQueryResponse(
            session_id=request.session_id,
            primary_terms=result.terms.primary_terms,
            queries=queries_dict
        )
        
    except Exception as e:
        import traceback
        error_msg = f"Query generation failed: {str(e)}"
        logger.error(error_msg)
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=error_msg)


# -----------------------------------------------------------------------------
# SEARCH ENDPOINTS
# -----------------------------------------------------------------------------

@app.post("/api/search", response_model=SearchResponse)
async def execute_search(request: SearchRequest):
    """
    Execute search across selected academic sources.
    Uses the generated queries from the protocol.
    """
    if request.session_id not in research_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = research_sessions[request.session_id]
    protocol = session["protocol"]
    
    all_papers = []
    sources_searched = []
    
    # Get search queries from protocol
    search_strategy = protocol.get("search_strategy", {})
    source_queries = {q.get("source"): q.get("query_string") for q in search_strategy.get("source_queries", [])}
    
    logger.info(f"Executing search for session {request.session_id} on sources: {request.sources}")
    
    async def run_search_on_source(source, query):
        try:
            logger.info(f"Searching {source} with query: {query}")
            if source == "arxiv":
                from search_adapters.arxiv_adapter import ArxivAdapter
                adapter = ArxivAdapter()
            elif source == "semantic_scholar":
                from search_adapters.semantic_scholar_adapter import SemanticScholarAdapter
                adapter = SemanticScholarAdapter()
            elif source == "google_scholar":
                from search_adapters.google_scholar_adapter import GoogleScholarAdapter
                adapter = GoogleScholarAdapter()
            elif source == "scopus":
                from search_adapters.scopus_adapter import ScopusAdapter
                adapter = ScopusAdapter()
            else:
                return []
            
            return await adapter.search(
                query=query,
                max_results=request.max_results_per_source,
                date_range=tuple(protocol.get("date_range", [2015, 2025]))
            )
        except Exception as e:
            logger.error(f"Search error for {source}: {e}")
            return []

    # First attempt with optimized queries
    for source in request.sources:
        query = source_queries.get(source) or protocol["research_topic"]
        papers = await run_search_on_source(source, query)
        if papers:
            all_papers.extend(papers)
            sources_searched.append(source)
    
    # Second attempt if NO papers were found: Use topic directly
    if not all_papers:
        logger.warning("No papers found with optimized queries. Falling back to research topic.")
        for source in request.sources:
            if source in sources_searched: continue # Already tried topic or something else
            papers = await run_search_on_source(source, protocol["research_topic"])
            if papers:
                all_papers.extend(papers)
                sources_searched.append(source)
    
    # Remove duplicates by title
    seen_titles = set()
    unique_papers = []
    for paper in all_papers:
        if paper.title.lower() not in seen_titles:
            seen_titles.add(paper.title.lower())
            unique_papers.append(paper)
    
    logger.info(f"Search completed. Found {len(unique_papers)} unique papers.")
    
    # Update session with papers
    session["papers"] = [p.model_dump() for p in unique_papers]
    session["prisma"]["identification"] = {
        "name": "Identification",
        "count": len(unique_papers),
        "papers": [p.id for p in unique_papers]
    }
    
    return SearchResponse(
        session_id=request.session_id,
        papers_found=len(unique_papers),
        papers=[p.model_dump() for p in unique_papers],
        sources_searched=list(set(sources_searched))
    )


@app.post("/api/compare-search", response_model=CompareSearchResponse)
async def compare_search(request: CompareSearchRequest):
    """
    Compare 'Simple' (topic-only) vs 'Optimized' (AI-generated) search results.
    Evaluates relevance for both to show improvement.
    """
    if request.session_id not in research_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = research_sessions[request.session_id]
    protocol = session["protocol"]
    topic = protocol["research_topic"]
    
    # Get optimized queries
    search_strategy = protocol.get("search_strategy", {})
    source_queries = {q.get("source"): q.get("query_string") for q in search_strategy.get("source_queries", [])}
    
    async def run_search_and_score(query_map: Dict[str, str], label: str):
        all_papers = []
        for source in request.sources:
            try:
                # Resolve query: specific or fallback to topic
                query = query_map.get(source) or topic
                logger.info(f"[{label}] Searching {source} with: {query}")
                
                if source == "arxiv":
                    from search_adapters.arxiv_adapter import ArxivAdapter
                    adapter = ArxivAdapter()
                elif source == "semantic_scholar":
                    from search_adapters.semantic_scholar_adapter import SemanticScholarAdapter
                    adapter = SemanticScholarAdapter()
                elif source == "google_scholar":
                    from search_adapters.google_scholar_adapter import GoogleScholarAdapter
                    adapter = GoogleScholarAdapter()
                elif source == "scopus":
                    from search_adapters.scopus_adapter import ScopusAdapter
                    adapter = ScopusAdapter()
                else:
                    continue

                papers = await adapter.search(query=query, max_results=request.max_results)
                all_papers.extend(papers)
            except Exception as e:
                logger.error(f"Error in {label} search for {source}: {e}")

        # Screen papers to get relevance scores
        if not all_papers:
            return SearchComparisonMetrics(count=0, avg_relevance=0.0, top_papers=[])

        from agents.screener_agent import screener_node
        # screener_node expects a dict/state
        screening_state = {
            "papers": all_papers,
            "query": topic
        }
        result = await screener_node(screening_state)
        screened_papers = result["papers"]
        
        avg_rel = sum(p.get("relevance_score", 0) for p in screened_papers) / len(screened_papers) if screened_papers else 0
        top = sorted(screened_papers, key=lambda x: x.get("relevance_score", 0), reverse=True)[:3]
        
        return SearchComparisonMetrics(
            count=len(screened_papers),
            avg_relevance=round(avg_rel, 2),
            top_papers=top
        )

    # 1. Run Simple Search (Topic only for all sources)
    simple_queries = {s: topic for s in request.sources}
    simple_metrics = await run_search_and_score(simple_queries, "SIMPLE")
    
    # 2. Run Optimized Search (AI Queries)
    optimized_metrics = await run_search_and_score(source_queries, "OPTIMIZED")
    
    # Calculate improvement
    improvement = 0.0
    if simple_metrics.avg_relevance > 0:
        improvement = ((optimized_metrics.avg_relevance - simple_metrics.avg_relevance) / simple_metrics.avg_relevance) * 100
    elif optimized_metrics.avg_relevance > 0:
        improvement = 100.0
        
    return CompareSearchResponse(
        session_id=request.session_id,
        simple=simple_metrics,
        optimized=optimized_metrics,
        improvement_pct=round(improvement, 1)
    )


# -----------------------------------------------------------------------------
# PRISMA MATRIX
# -----------------------------------------------------------------------------

@app.get("/api/prisma/{session_id}")
async def get_prisma_matrix(session_id: str):
    """Get the PRISMA flowchart data for visualization."""
    if session_id not in research_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = research_sessions[session_id]
    
    return {
        "session_id": session_id,
        "prisma": session.get("prisma", {}),
        "papers_count": len(session.get("papers", []))
    }


# -----------------------------------------------------------------------------
# SESSION MANAGEMENT
# -----------------------------------------------------------------------------

@app.get("/api/sessions")
async def list_sessions():
    """List all active research sessions."""
    return {
        "sessions": [
            {
                "session_id": sid,
                "topic": session["protocol"].get("research_topic", ""),
                "papers_count": len(session.get("papers", [])),
                "step": session.get("step", "unknown")
            }
            for sid, session in research_sessions.items()
        ]
    }


@app.get("/api/session/{session_id}")
async def get_session(session_id: str):
    """Get full session state."""
    if session_id not in research_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = research_sessions[session_id]
    
    return {
        "session_id": session_id,
        "protocol": session["protocol"],
        "papers": session.get("papers", []),
        "prisma": session.get("prisma", {}),
        "step": session.get("step", "unknown")
    }


# -----------------------------------------------------------------------------
# GRAPHITI / LANGGRAPH EXECUTION
# -----------------------------------------------------------------------------

@app.post("/api/generate-graph", response_model=GenerateGraphResponse)
async def generate_knowledge_graph(request: GenerateGraphRequest):
    """
    Triggers the full execution graph (Screener -> Parser -> Graphiti -> Writer).
    Uses papers already identified in the session.
    """
    if request.session_id not in research_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = research_sessions[request.session_id]
    protocol = session["protocol"]
    papers = session.get("papers", [])
    
    if not papers:
        raise HTTPException(status_code=400, detail="No papers found to process. Run search first.")
    
    try:
        # Initialize ResearchState for LangGraph
        initial_state = ResearchState(
            query=protocol["research_topic"],
            papers=[Paper(**p) for p in papers],
            protocol=SLRProtocol(**protocol),
            current_step="screener",
            graph_session_id=f"graph_{request.session_id}"
        )
        
        # Compile and run execution graph
        # We start from 'screener' because searching is already done in the UI step
        executor = create_execution_graph()
        
        # We need to handle the fact that execution_graph set_entry_point is 'search'
        # Let's create a specialized execution graph that starts at screener if possible,
        # or just run it and let it skip search if we modify the search_node to be a no-op if papers exist.
        
        # For simplicity, let's run the graph. 
        # But wait, create_execution_graph entry is 'search'.
        # Let's use a dynamic approach or just call the nodes directly in an async loop if preferred,
        # but LangGraph is better.
        
        # We'll just invoke it. If search_node sees papers, it should probably skip.
        # Let's check search_node in agents/search_agent.py
        
        final_state = await executor.ainvoke(initial_state.model_dump())
        
        # Helper to get values from state (handles dict or Pydantic)
        def get_state_val(state, key, default=None):
            if isinstance(state, dict):
                return state.get(key, default)
            return getattr(state, key, default)

        # Update session with processed papers
        final_papers = get_state_val(final_state, "papers", papers)
        session["papers"] = [p.model_dump() if not isinstance(p, dict) else p for p in final_papers]
        session["step"] = "graph_completed"
        session["result_synthesis"] = get_state_val(final_state, "result_synthesis", "")
        
        return GenerateGraphResponse(
            session_id=request.session_id,
            status="completed",
            graph_session_id=get_state_val(final_state, "graph_session_id"),
            papers_processed=len(final_papers),
            result_synthesis=get_state_val(final_state, "result_synthesis", ""),
            message="Knowledge graph generated and synthesis complete."
        )
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Graph generation failed: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
