"""
SciMind SLR Protocol Schemas
Extended models for systematic literature review workflow.
All fields are EDITABLE by the user.
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any, Tuple
from enum import Enum


class QuestionType(str, Enum):
    """Type of research question."""
    PRIMARY = "primary"
    SECONDARY = "secondary"


class SearchSource(str, Enum):
    """Supported academic search sources."""
    ARXIV = "arxiv"
    SEMANTIC_SCHOLAR = "semantic_scholar"
    GOOGLE_SCHOLAR = "google_scholar"
    SCOPUS = "scopus"
    IEEE = "ieee"
    PUBMED = "pubmed"


# =============================================================================
# RESEARCH QUESTIONS
# =============================================================================

class ResearchQuestion(BaseModel):
    """A research question with PICOC structure."""
    id: str = Field(..., description="Unique identifier for the question")
    question: str = Field(..., description="The research question text")
    question_type: QuestionType = Field(QuestionType.PRIMARY, description="Primary or secondary")
    objective: str = Field("", description="Objective this question aims to achieve")
    keywords: List[str] = Field(default_factory=list, description="Keywords extracted from question")
    
    # PICOC components (optional, for structured questions)
    population: Optional[str] = Field(None, description="Who/what is being studied")
    intervention: Optional[str] = Field(None, description="What is proposed/evaluated")
    comparison: Optional[str] = Field(None, description="What it's compared against")
    outcome: Optional[str] = Field(None, description="Expected results/effects")
    context: Optional[str] = Field(None, description="Context/environment of study")


# =============================================================================
# INCLUSION/EXCLUSION CRITERIA
# =============================================================================

class Criterion(BaseModel):
    """A single criterion with ID and description."""
    id: str
    description: str
    is_active: bool = True


class InclusionExclusionCriteria(BaseModel):
    """Inclusion and exclusion criteria - EDITABLE by user."""
    inclusion: List[Criterion] = Field(
        default_factory=lambda: [
            Criterion(id="I1", description="Published in the last 10 years (2015-2025)"),
            Criterion(id="I2", description="Peer-reviewed journal or conference paper"),
            Criterion(id="I3", description="Available in English or Spanish"),
            Criterion(id="I4", description="Full text accessible"),
        ]
    )
    exclusion: List[Criterion] = Field(
        default_factory=lambda: [
            Criterion(id="E1", description="Opinion articles without empirical data"),
            Criterion(id="E2", description="Duplicate publications"),
            Criterion(id="E3", description="Non-peer-reviewed sources (blogs, news)"),
            Criterion(id="E4", description="Papers not directly related to research topic"),
        ]
    )


# =============================================================================
# QUALITY EVALUATION CRITERIA
# =============================================================================

class QualityCriterion(BaseModel):
    """A quality evaluation criterion with scoring."""
    id: str
    question: str = Field(..., description="Question to evaluate quality, e.g., 'Is the methodology clearly described?'")
    max_score: int = Field(1, description="Maximum score (typically 0-1 or 0-2)")
    weight: float = Field(1.0, description="Weight for weighted scoring")


class QualityEvaluationCriteria(BaseModel):
    """Quality assessment criteria for included papers - EDITABLE."""
    criteria: List[QualityCriterion] = Field(
        default_factory=lambda: [
            QualityCriterion(id="Q1", question="Is the research objective clearly stated?"),
            QualityCriterion(id="Q2", question="Is the methodology adequately described?"),
            QualityCriterion(id="Q3", question="Are the results clearly presented?"),
            QualityCriterion(id="Q4", question="Are limitations discussed?"),
            QualityCriterion(id="Q5", question="Are conclusions supported by data?"),
        ]
    )
    min_score_threshold: float = Field(0.6, description="Minimum normalized score to include (0-1)")


# =============================================================================
# SEARCH QUERY
# =============================================================================

class SearchQuery(BaseModel):
    """A search query for a specific source with its syntax."""
    source: SearchSource
    query_string: str
    explanation: str = Field("", description="AI-generated explanation of why this query was structured this way")
    fields: List[str] = Field(default_factory=lambda: ["title", "abstract", "keywords"])
    date_range: Optional[Tuple[int, int]] = None
    
    @property
    def syntax_type(self) -> str:
        """Return the syntax type for this source."""
        if self.source == SearchSource.SCOPUS:
            return "scopus"
        elif self.source == SearchSource.GOOGLE_SCHOLAR:
            return "google_scholar"
        return "standard"


class SearchStrategy(BaseModel):
    """Complete search strategy with terms and queries for all sources."""
    primary_terms: List[str] = Field(default_factory=list, description="Main search terms")
    synonyms: Dict[str, List[str]] = Field(default_factory=dict, description="Synonyms for each term")
    boolean_query: str = Field("", description="Base boolean query")
    source_queries: List[SearchQuery] = Field(default_factory=list, description="Queries per source")


# =============================================================================
# SLR PROTOCOL (Main container)
# =============================================================================

class SLRProtocol(BaseModel):
    """
    Complete SLR Protocol - EDITABLE by user.
    This is the main configuration for a systematic literature review.
    """
    # Basic info
    research_topic: str = Field(..., description="Research topic entered manually by user")
    research_title: str = Field("", description="Title of the SLR")
    authors: List[str] = Field(default_factory=list, description="List of authors of the review")
    
    # Research questions
    research_questions: List[ResearchQuestion] = Field(
        default_factory=list, 
        description="Research questions - can be improved by AI"
    )
    objectives: List[str] = Field(default_factory=list, description="SLR objectives")
    
    # Criteria
    criteria: InclusionExclusionCriteria = Field(
        default_factory=InclusionExclusionCriteria,
        description="Inclusion/exclusion criteria - EDITABLE"
    )
    quality_criteria: QualityEvaluationCriteria = Field(
        default_factory=QualityEvaluationCriteria,
        description="Quality evaluation criteria - EDITABLE"
    )
    
    # Search configuration
    search_strategy: SearchStrategy = Field(
        default_factory=SearchStrategy,
        description="Search strategy with multi-source queries"
    )
    active_sources: List[SearchSource] = Field(
        default_factory=lambda: [SearchSource.ARXIV, SearchSource.SEMANTIC_SCHOLAR],
        description="Which sources to search"
    )
    
    # Date and language filters
    date_range: Tuple[int, int] = Field((2015, 2025), description="Publication year range")
    languages: List[str] = Field(default_factory=lambda: ["en", "es"], description="Accepted languages")


# =============================================================================
# PAPER MODEL (Extended)
# =============================================================================

class PaperStatus(str, Enum):
    """Status of a paper in the review process."""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    DOWNLOADED = "downloaded"
    PARSED = "parsed"
    ERROR = "error"
    CONTENT_MISSING = "content_missing"


class ScreeningDecision(BaseModel):
    """Decision from the screening agent."""
    paper_id: str
    included: bool
    inclusion_criteria_met: List[str] = Field(default_factory=list)
    exclusion_criteria_triggered: List[str] = Field(default_factory=list)
    score: float = 0.0
    reasoning: str = ""


class QualityAssessment(BaseModel):
    """Quality assessment scores for a paper."""
    paper_id: str
    scores: Dict[str, int] = Field(default_factory=dict, description="Criterion ID -> Score")
    total_score: float = 0.0
    normalized_score: float = 0.0  # 0-1
    passes_threshold: bool = False


class Paper(BaseModel):
    """Represents a scientific paper in the research process."""
    id: str = Field(default="", description="Unique ID")
    title: str = Field(..., description="Title of the paper")
    url: str = Field(..., description="URL to the paper PDF or Abstract")
    abstract: str = Field(..., description="Abstract of the paper")
    authors: List[str] = Field(default_factory=list, description="List of authors")
    year: Optional[int] = Field(None, description="Publication year")
    doi: Optional[str] = Field(None, description="DOI if available")
    source: SearchSource = Field(SearchSource.ARXIV, description="Where the paper was found")
    
    # Content
    content: Optional[str] = Field(None, description="Full text content markdown")
    structure_data: Optional[Dict[str, Any]] = Field(None, description="Structured data parsed by nemotron-parse")
    pdf_path: Optional[str] = Field(None, description="Local path to downloaded PDF")
    
    # Review status
    status: PaperStatus = Field(PaperStatus.PENDING, description="Current status in workflow")
    screening: Optional[ScreeningDecision] = Field(None, description="Screening decision")
    quality: Optional[QualityAssessment] = Field(None, description="Quality assessment")
    
    # Legacy fields for compatibility
    relevance_score: float = Field(0.0, description="Relevance score assigned by Screener")
    relevance_reason: str = Field("", description="Reason for inclusion/exclusion")


# =============================================================================
# DOCUMENT ARTIFACTS
# =============================================================================

class DocumentArtifact(BaseModel):
    """Represents a generated output (PDF, MD, LaTeX)."""
    id: str
    type: str = Field(..., description="pdf | markdown | latex")
    title: str
    path: str
    created_at: str
    metadata: Dict[str, Any] = Field(default_factory=dict)


class ArtifactStatus(str, Enum):
    """Status of an editable artifact."""
    DRAFT = "draft"
    APPROVED = "approved"
    TO_COMPILE = "to_compile"


class Artifact(BaseModel):
    """An editable piece of text (artifact) extracted from a document."""
    id: str
    document_id: str
    section: str
    original_text: str
    user_text: str
    status: ArtifactStatus = ArtifactStatus.DRAFT
    version: int = 1
    history: List[Dict[str, Any]] = Field(default_factory=list) # [{timestamp, text, author}]
    last_updated: Optional[str] = None


# =============================================================================
# PRISMA MATRIX
# =============================================================================

class PRISMAStage(BaseModel):
    """A stage in the PRISMA flowchart."""
    name: str
    count: int
    papers: List[str] = Field(default_factory=list, description="Paper IDs in this stage")


class PRISMAMatrix(BaseModel):
    """PRISMA flowchart data for visualization."""
    identification: PRISMAStage = Field(default_factory=lambda: PRISMAStage(name="Identification", count=0))
    duplicates_removed: PRISMAStage = Field(default_factory=lambda: PRISMAStage(name="Duplicates Removed", count=0))
    screening: PRISMAStage = Field(default_factory=lambda: PRISMAStage(name="Screening", count=0))
    excluded_screening: PRISMAStage = Field(default_factory=lambda: PRISMAStage(name="Excluded (Screening)", count=0))
    eligibility: PRISMAStage = Field(default_factory=lambda: PRISMAStage(name="Eligibility", count=0))
    excluded_eligibility: PRISMAStage = Field(default_factory=lambda: PRISMAStage(name="Excluded (Eligibility)", count=0))
    included: PRISMAStage = Field(default_factory=lambda: PRISMAStage(name="Included", count=0))


# =============================================================================
# RESEARCH STATE (Extended)
# =============================================================================

class ResearchState(BaseModel):
    """The shared state of the research graph - Extended for full SLR workflow."""
    # Protocol
    protocol: SLRProtocol = Field(..., description="The SLR protocol configuration")
    
    # Legacy compatibility
    query: str = Field("", description="Main research query (derived from protocol)")
    sub_questions: List[str] = Field(default_factory=list, description="Sub-questions (derived from protocol)")
    
    # Papers
    papers: List[Paper] = Field(default_factory=list, description="List of gathered papers")
    prisma: PRISMAMatrix = Field(default_factory=PRISMAMatrix, description="PRISMA flowchart data")
    
    # Outputs
    draft_sections: Dict[str, str] = Field(default_factory=dict, description="Drafted sections of the SLR")
    latex_report: Optional[str] = Field(None, description="Report in LaTeX format")
    prisma_image_path: Optional[str] = Field(None, description="Path to the generated PRISMA diagram image")
    documents: List[DocumentArtifact] = Field(default_factory=list, description="Generated documents (PDFs, MDs)")
    artifacts: List[Artifact] = Field(default_factory=list, description="Editable fragments (artifacts)")
    reasoning_traces: List[str] = Field(default_factory=list, description="Thinking process logs (CoT)")
    
    # Workflow state
    current_step: str = Field("protocol_definition", description="Current step in the workflow")
    
    # Human-in-the-Loop fields
    plan_markdown: str = Field("", description="Markdown-formatted plan for user review")
    plan_approved: bool = Field(False, description="Whether the user approved the plan")
    user_feedback: Optional[str] = Field(None, description="User feedback to modify the plan")
    
    # Knowledge Graph (Graphiti) fields
    graph_session_id: Optional[str] = Field(None, description="Graphiti session/group ID for this research")

    # Timing metrics (per phase + totals)
    timings: Dict[str, Any] = Field(default_factory=dict, description="Timing metrics for the workflow")
