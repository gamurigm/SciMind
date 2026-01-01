from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional
from pydantic import BaseModel, Field
from app.services.research_service import research_service
from app.schemas import SLRProtocol, ResearchQuestion

router = APIRouter(prefix="/api", tags=["Protocol"])

# --- Request/Response Models ---

class CreateProtocolRequest(BaseModel):
    research_topic: str
    research_title: str = ""
    initial_questions: List[str] = []
    date_range: Optional[List[int]] = None

class ProtocolResponse(BaseModel):
    session_id: str
    protocol: SLRProtocol
    status: str

class UpdateCriteriaRequest(BaseModel):
    session_id: str
    inclusion: Optional[List[dict]] = None
    exclusion: Optional[List[dict]] = None
    quality: Optional[List[dict]] = None

# --- Endpoints ---

@router.post("/protocol", response_model=ProtocolResponse)
async def create_protocol(request: CreateProtocolRequest):
    """Create a new SLR protocol."""
    session_id, protocol, status = await research_service.create_protocol(
        request.research_topic,
        request.initial_questions,
        request.research_title,
        request.date_range
    )
    return ProtocolResponse(session_id=session_id, protocol=protocol, status=status)

@router.get("/protocol/{session_id}")
async def get_protocol(session_id: str):
    """Get the current protocol for a session."""
    try:
        session = research_service.get_session_state(session_id)
        return {
            "session_id": session_id,
            "protocol": session["protocol"],
            "step": session.get("step", "unknown")
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.put("/protocol/{session_id}/criteria")
async def update_criteria(session_id: str, request: UpdateCriteriaRequest):
    """Update inclusion/exclusion criteria."""
    success = research_service.update_criteria(
        session_id,
        request.inclusion,
        request.exclusion,
        request.quality
    )
    if not success:
        raise HTTPException(status_code=404, detail="Session not found")
    return {"status": "success", "session_id": session_id}
