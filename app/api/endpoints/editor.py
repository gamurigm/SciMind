from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
import os
import glob
import asyncio
import logging
from app.services.writer_service import writer_service
from app.repositories.session_repository import session_repo

# Logger for this endpoint
logger = logging.getLogger("scimind.api.editor")

router = APIRouter(prefix="/api/editor", tags=["Live Editor"])

class UpdateDraftRequest(BaseModel):
    markdown: str
    session_id: str

class CompileRequest(BaseModel):
    markdown: str
    session_id: str
    title: Optional[str] = "SLR Report"

@router.get("/{session_id}/draft")
async def get_draft(session_id: str):
    """Retrieves the current MarkDown draft and available assets."""
    draft_path = os.path.join("outputs", f"session_{session_id}", "draft_report.md")
    
    if not os.path.exists(draft_path):
        raise HTTPException(status_code=404, detail="Draft not found. Make sure Research Process reached Write stage.")
        
    with open(draft_path, "r", encoding="utf-8") as f:
        content = f.read()
        
    # Look for PDF in session documents
    session = session_repo.get_by_id(session_id)
    pdf_url = None
    images = []
    
    if session:
        # Get PDF from documents list
        docs = session.get("documents", [])
        for doc in docs:
            if doc.get("type") == "pdf":
                path = doc.get("path", "")
                if path:
                    # Convert absolute/relative path to URL
                    pdf_filename = os.path.basename(path)
                    session_dir = f"session_{session_id}"
                    pdf_url = f"/outputs/{session_dir}/{pdf_filename}".replace("\\", "/")
                    break
        
        # Look for images in session directory
        assets_dir = os.path.join("outputs", f"session_{session_id}")
        if os.path.exists(assets_dir):
            for ext in ["*.png", "*.jpg", "*.jpeg"]:
                images.extend([os.path.basename(p) for p in glob.glob(os.path.join(assets_dir, ext))])
            
    return {
        "session_id": session_id,
        "markdown": content,
        "images": images,
        "pdf_url": pdf_url,
        "last_updated": os.path.getmtime(draft_path)
    }

@router.post("/{session_id}/save")
async def save_draft(session_id: str, request: UpdateDraftRequest):
    """Saves changes to the markdown draft."""
    draft_path = os.path.join("outputs", f"session_{session_id}", "draft_report.md")
    os.makedirs(os.path.dirname(draft_path), exist_ok=True)
    
    with open(draft_path, "w", encoding="utf-8") as f:
        f.write(request.markdown)
        
    return {"status": "saved", "path": draft_path}

@router.post("/{session_id}/compile")
async def compile_draft(session_id: str, request: CompileRequest):
    """Triggers compilation of the provided MD to PDF."""
    logger.info(f"--- Starting compilation request for session {session_id} ---")
    try:
        # 1. Save the draft state first
        logger.debug("Saving draft before compilation...")
        await save_draft(session_id, UpdateDraftRequest(markdown=request.markdown, session_id=session_id))
        
        # 2. Trigger compilation
        logger.debug("Calling writer_service.compile_from_markdown...")
        
        # Explicitly await the service call
        result = await writer_service.compile_from_markdown(
            session_id=session_id, 
            markdown_content=request.markdown, 
            title=request.title or "SLR Report"
        )
        
        # Double check if result is a coroutine (failsafe)
        if asyncio.iscoroutine(result):
            logger.warning("Failsafe: Result was a coroutine, awaiting again.")
            result = await result
            
        logger.debug(f"Compilation result type: {type(result)}")
        
        # 3. Handle result dictionary
        if isinstance(result, dict) and result.get("status") == "ok":
            pdf_path = result.get("pdf", "")
            if pdf_path:
                session_dir = os.path.basename(os.path.dirname(pdf_path))
                pdf_filename = os.path.basename(pdf_path)
                pdf_url = f"/outputs/{session_dir}/{pdf_filename}".replace("\\", "/")
                logger.info(f"Compilation successful: {pdf_url}")
                return {"status": "success", "pdf_url": pdf_url}
        
        # Error handling
        error_msg = result.get("message") if isinstance(result, dict) else "Unknown compilation error"
        logger.error(f"Compilation failed: {error_msg}")
        raise HTTPException(status_code=500, detail=f"LaTeX Error: {error_msg}")
            
    except Exception as e:
        logger.exception("Unexpected error in compile_draft")
        raise HTTPException(status_code=500, detail=f"Server Error: {str(e)}")
