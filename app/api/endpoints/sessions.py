from fastapi import APIRouter, HTTPException
from app.repositories.session_repository import session_repo

router = APIRouter(prefix="/api", tags=["Sessions"])

@router.get("/sessions")
async def list_sessions():
    """List all active research sessions."""
    return {"sessions": session_repo.list_all()}

@router.get("/session/{session_id}")
async def get_all_session_data(session_id: str):
    """Get full session state."""
    session = session_repo.get_by_id(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return {
        "session_id": session_id,
        "protocol": session["protocol"],
        "papers": session.get("papers", []),
        "documents": session.get("documents", []),
        "prisma": session.get("prisma", {}),
        "step": session.get("step", "unknown"),
        "result_synthesis": session.get("result_synthesis", "")
    }

@router.get("/sessions/{session_id}/documents")
async def list_session_documents(session_id: str):
    """List all documents for a given session."""
    session = session_repo.get_by_id(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return {"documents": session.get("documents", [])}

@router.get("/documents/{doc_id}")
async def get_document(doc_id: str):
    """Get a document by ID across all sessions."""
    for session_id, session in session_repo.sessions.items():
        for doc in session.get("documents", []):
            if doc.get("id") == doc_id:
                return doc
    raise HTTPException(status_code=404, detail="Document not found")

@router.get("/session-status/{session_id}")
async def get_session_status(session_id: str):
    """Get current status and logs."""
    session = session_repo.get_by_id(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return {
        "session_id": session_id,
        "status": session.get("step", "unknown"),
        "logs": session.get("logs", []),
        "progress": session.get("progress", 0)
    }

@router.get("/prisma/{session_id}")
async def get_prisma_matrix(session_id: str):
    """Get PRISMA data."""
    session = session_repo.get_by_id(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return {
        "session_id": session_id,
        "prisma": session.get("prisma", {}),
        "papers_count": len(session.get("papers", []))
    }
