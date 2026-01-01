from fastapi import APIRouter, HTTPException, Depends
from app.core.dependencies import get_session_service
from app.services.session_service import SessionService

router = APIRouter(prefix="/api", tags=["Sessions"])

@router.get("/sessions")
async def list_sessions(service: SessionService = Depends(get_session_service)):
    """List all active research sessions."""
    return {"sessions": service.list_sessions()}

@router.get("/session/{session_id}")
async def get_all_session_data(
    session_id: str,
    service: SessionService = Depends(get_session_service)
):
    """Get full session state."""
    try:
        session = service.get_session(session_id)
        return {
            "session_id": session_id,
            "protocol": session["protocol"],
            "papers": session.get("papers", []),
            "documents": session.get("documents", []),
            "prisma": session.get("prisma", {}),
            "step": session.get("step", "unknown"),
            "result_synthesis": session.get("result_synthesis", "")
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.get("/sessions/{session_id}/documents")
async def list_session_documents(
    session_id: str,
    service: SessionService = Depends(get_session_service)
):
    """List all documents for a given session."""
    try:
        session = service.get_session(session_id)
        return {"documents": session.get("documents", [])}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.get("/documents/{doc_id}")
async def get_document(
    doc_id: str,
    service: SessionService = Depends(get_session_service)
):
    """Get a document by ID across all sessions."""
    # This logic is a bit legacy, but keeping it for now
    for session in service.list_sessions():
        # Session summarized in list_all might not have documents full content
        # Better retrieve full session
        full_session = service.repo.get_by_id(session["session_id"])
        for doc in full_session.get("documents", []):
            if doc.get("id") == doc_id:
                return doc
    raise HTTPException(status_code=404, detail="Document not found")

@router.get("/session-status/{session_id}")
async def get_session_status(
    session_id: str,
    service: SessionService = Depends(get_session_service)
):
    """Get current status and logs."""
    try:
        session = service.get_session(session_id)
        return {
            "session_id": session_id,
            "status": session.get("step", "unknown"),
            "logs": session.get("logs", []),
            "progress": session.get("progress", 0)
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.get("/prisma/{session_id}")
async def get_prisma_matrix(
    session_id: str,
    service: SessionService = Depends(get_session_service)
):
    """Get PRISMA data."""
    try:
        session = service.get_session(session_id)
        return {
            "session_id": session_id,
            "prisma": session.get("prisma", {}),
            "papers_count": len(session.get("papers", []))
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
