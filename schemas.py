from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class Paper(BaseModel):
    """Represents a scientific paper in the research process."""
    title: str = Field(..., description="Title of the paper")
    url: str = Field(..., description="URL to the paper PDF or Abstract")
    abstract: str = Field(..., description="Abstract of the paper")
    authors: List[str] = Field(default_factory=list, description="List of authors")
    year: Optional[int] = Field(None, description="Publication year")
    content: Optional[str] = Field(None, description="Full text content markdown")
    structure_data: Optional[Dict[str, Any]] = Field(None, description="Structured data parsed by nemotron-parse")
    status: str = Field("pending", description="Status: pending, approved, rejected")
    relevance_score: float = Field(0.0, description="Relevance score assigned by Screener")
    relevance_reason: str = Field("", description="Reason for inclusion/exclusion")

class ResearchState(BaseModel):
    """The shared state of the research graph."""
    query: str = Field(..., description="Main research query from user")
    sub_questions: List[str] = Field(default_factory=list, description="Decomposed sub-questions")
    papers: List[Paper] = Field(default_factory=list, description="List of gathered papers")
    draft_sections: Dict[str, str] = Field(default_factory=dict, description="Drafted sections of the SLR")
    reasoning_traces: List[str] = Field(default_factory=list, description="Thinking process logs (CoT)")
    current_step: str = Field("planning", description="Current step in the workflow")
    
    # Human-in-the-Loop fields
    plan_markdown: str = Field("", description="Markdown-formatted plan for user review")
    plan_approved: bool = Field(False, description="Whether the user approved the plan")
    user_feedback: Optional[str] = Field(None, description="User feedback to modify the plan")
    
    # Knowledge Graph (Graphiti) fields
    graph_session_id: Optional[str] = Field(None, description="Graphiti session/group ID for this research")
