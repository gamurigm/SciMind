from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional
from pydantic import BaseModel, Field
from app.core.dependencies import get_protocol_service, get_session_service
from app.services.protocol_service import ProtocolService
from app.services.session_service import SessionService
from app.schemas import SLRProtocol, ResearchQuestion

router = APIRouter(prefix="/api", tags=["Protocol"])

# --- Request/Response Models ---

class CreateProtocolRequest(BaseModel):
    research_topic: str
    research_title: str = ""
    initial_questions: List[str] = []
    authors: List[str] = []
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
async def create_protocol(
    request: CreateProtocolRequest, 
    service: ProtocolService = Depends(get_protocol_service)
):
    """Create a new SLR protocol."""
    try:
        session_id, protocol, status = await service.create_protocol(
            request.research_topic,
            request.initial_questions,
            request.research_title,
            request.authors,
            request.date_range
        )
        return ProtocolResponse(session_id=session_id, protocol=protocol, status=status)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/protocol/{session_id}")
async def get_protocol(
    session_id: str, 
    service: SessionService = Depends(get_session_service)
):
    """Get the current protocol for a session."""
    try:
        session = service.get_session(session_id)
        return {
            "session_id": session_id,
            "protocol": session["protocol"],
            "step": session.get("step", "unknown")
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.put("/protocol/{session_id}/criteria")
async def update_criteria(
    session_id: str, 
    request: UpdateCriteriaRequest,
    service: ProtocolService = Depends(get_protocol_service)
):
    """Update inclusion/exclusion criteria."""
    success = service.update_criteria(
        session_id,
        request.inclusion,
        request.exclusion,
        request.quality
    )
    if not success:
        raise HTTPException(status_code=404, detail="Session not found")
    return {"status": "success", "session_id": session_id}
