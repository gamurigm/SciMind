"""
SciMind API Server - v2 with Human-in-the-Loop and Knowledge Graph
Provides a two-step research workflow:
1. POST /api/research/plan - Generate and review research plan
2. POST /api/research/execute - Execute approved plan
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from contextlib import asynccontextmanager
import uuid

from .main_graph import create_planning_only_graph, create_execution_graph

# Session storage (in production, use Redis or database)
research_sessions: Dict[str, dict] = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Initializing SciMind API v2...")
    yield
    print("Shutting down SciMind API")


app = FastAPI(
    lifespan=lifespan,
    title="SciMind API",
    description="AI-powered Systematic Literature Review with Human-in-the-Loop",
    version="2.0.0"
)

# Enable CORS for web UI
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# === Request/Response Models ===

class PlanRequest(BaseModel):
    """Request to generate a research plan"""
    query: str = Field(..., description="The research topic/question")


class PlanResponse(BaseModel):
    """Response containing the generated plan"""
    session_id: str = Field(..., description="Session ID for this research")
    query: str
    plan_markdown: str = Field(..., description="Human-readable plan in Markdown")
    sub_questions: List[str] = Field(default_factory=list)
    status: str = "awaiting_approval"


class FeedbackRequest(BaseModel):
    """Request to provide feedback and refine the plan"""
    session_id: str
    feedback: str = Field(..., description="User feedback to modify the plan")


class ExecuteRequest(BaseModel):
    """Request to execute an approved plan"""
    session_id: str
    approved: bool = True
    modified_questions: Optional[List[str]] = Field(
        None, 
        description="Optionally provide modified questions (overrides AI-generated)"
    )


class ExecuteResponse(BaseModel):
    """Response from research execution"""
    session_id: str
    query: str
    status: str
    papers_found: int
    papers_approved: int
    draft_sections: Dict[str, str]
    graph_session_id: Optional[str] = None


class GraphQueryRequest(BaseModel):
    """Request to query the knowledge graph"""
    session_id: str
    query: str = Field(..., description="Natural language query for the graph")


# === Endpoints ===

@app.get("/")
def root():
    return {"status": "SciMind API v2 is running", "features": ["HitL", "KnowledgeGraph"]}


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/api/research/plan", response_model=PlanResponse)
async def create_plan(request: PlanRequest):
    """
    Step 1: Generate a research plan for user review.
    Returns a Markdown-formatted plan that the user can approve or modify.
    """
    session_id = f"session_{uuid.uuid4().hex[:12]}"
    
    initial_state = {
        "query": request.query,
        "sub_questions": [],
        "papers": [],
        "draft_sections": {},
        "current_step": "planning",
        "plan_approved": False,
        "plan_markdown": "",
        "user_feedback": None,
        "graph_session_id": None,
        "reasoning_traces": []
    }
    
    try:
        planning_graph = create_planning_only_graph()
        result = planning_graph.invoke(initial_state)
        
        # Store session for later execution
        research_sessions[session_id] = result
        
        return PlanResponse(
            session_id=session_id,
            query=request.query,
            plan_markdown=result.get("plan_markdown", ""),
            sub_questions=result.get("sub_questions", []),
            status="awaiting_approval"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Planning failed: {str(e)}")


@app.post("/api/research/refine", response_model=PlanResponse)
async def refine_plan(request: FeedbackRequest):
    """
    Refine the research plan based on user feedback.
    Call this before /execute if you want to modify the plan.
    """
    if request.session_id not in research_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    state = research_sessions[request.session_id]
    state["user_feedback"] = request.feedback
    
    try:
        planning_graph = create_planning_only_graph()
        result = planning_graph.invoke(state)
        
        # Update session
        research_sessions[request.session_id] = result
        
        return PlanResponse(
            session_id=request.session_id,
            query=result.get("query", ""),
            plan_markdown=result.get("plan_markdown", ""),
            sub_questions=result.get("sub_questions", []),
            status="awaiting_approval"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Refinement failed: {str(e)}")


@app.post("/api/research/execute", response_model=ExecuteResponse)
async def execute_research(request: ExecuteRequest):
    """
    Step 2: Execute the approved research plan.
    Runs the full pipeline: search -> screen -> parse -> graph -> write
    """
    if request.session_id not in research_sessions:
        raise HTTPException(status_code=404, detail="Session not found. Call /plan first.")
    
    state = research_sessions[request.session_id]
    
    if not request.approved:
        raise HTTPException(
            status_code=400, 
            detail="Plan not approved. Set approved=true or use /refine first."
        )
    
    # Apply any user modifications to questions
    if request.modified_questions:
        state["sub_questions"] = request.modified_questions
    
    # Mark as approved
    state["plan_approved"] = True
    
    try:
        execution_graph = create_execution_graph()
        result = execution_graph.invoke(state)
        
        # Update session with final state
        research_sessions[request.session_id] = result
        
        papers = result.get("papers", [])
        approved_papers = [p for p in papers if p.get("status") == "approved"]
        
        return ExecuteResponse(
            session_id=request.session_id,
            query=result.get("query", ""),
            status="completed",
            papers_found=len(papers),
            papers_approved=len(approved_papers),
            draft_sections=result.get("draft_sections", {}),
            graph_session_id=result.get("graph_session_id")
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Execution failed: {str(e)}")


@app.post("/api/research/graph/query")
async def query_knowledge_graph(request: GraphQueryRequest):
    """
    Query the knowledge graph built from the research.
    Returns semantic relationships and facts.
    """
    if request.session_id not in research_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    state = research_sessions[request.session_id]
    graph_session_id = state.get("graph_session_id")
    
    if not graph_session_id:
        raise HTTPException(
            status_code=400, 
            detail="No knowledge graph built for this session. Execute research first."
        )
    
    try:
        from .agents.graph_agent import query_graph
        results = await query_graph(graph_session_id, request.query)
        
        return {
            "session_id": request.session_id,
            "graph_session_id": graph_session_id,
            "query": request.query,
            "results": results
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Graph query failed: {str(e)}")


@app.get("/api/sessions/{session_id}")
async def get_session(session_id: str):
    """Get the current state of a research session."""
    if session_id not in research_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    state = research_sessions[session_id]
    papers = state.get("papers", [])
    
    return {
        "session_id": session_id,
        "query": state.get("query"),
        "status": "completed" if state.get("draft_sections") else "in_progress",
        "plan_approved": state.get("plan_approved", False),
        "sub_questions": state.get("sub_questions", []),
        "papers_count": len(papers),
        "graph_session_id": state.get("graph_session_id")
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
