from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
from pathlib import Path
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
    # Use absolute path based on this file's location to avoid CWD issues
    # editor.py is in app/api/endpoints/ -> parents[3] is SciMind root
    root_dir = Path(__file__).resolve().parents[3]
    
    # Try to find the correct directory (handle graph_ prefix or session_ prefix)
    possible_dirs = [
        f"session_{session_id}",
        f"graph_{session_id}",
        session_id
    ]
    
    session_dir = None
    for d in possible_dirs:
        p = root_dir / "outputs" / d
        if p.exists():
            session_dir = p
            break
            
    if session_dir is None:
        # Fallback
        session_dir = root_dir / "outputs" / f"session_{session_id}"

    draft_path = session_dir / "draft_report.md"
    pdf_path = session_dir / "final_report.pdf"
    
    logger.info(f"Root dir: {root_dir}")
    logger.info(f"Fetching draft for session {session_id} at {draft_path}")
    
    if not draft_path.exists():
        logger.warning(f"Draft not found at {draft_path}")
        # Check session status for friendly error
        session = session_repo.get_by_id(session_id)
        if session:
            logs = session.get("logs", [])
            last_log = logs[-1] if logs else "No logs available."
            step = session.get("step", "unknown")
            
            if step == "error":
                return {
                    "session_id": session_id,
                    "markdown": f"# Error en la Generación\n\nOcurrió un problema durante la generación del reporte.\n\n**Último registro:** {last_log}\n\nPor favor revise la configuración o intente nuevamente.",
                    "images": [],
                    "pdf_url": None,
                    "last_updated": 0
                }
            elif step != "graph_completed": # In progress or stuck
                 return {
                    "session_id": session_id,
                    "markdown": f"# Generación en Progreso\n\nEl reporte se está generando. Por favor espere.\n\n**Estado actual:** {step}\n**Último registro:** {last_log}",
                    "images": [],
                    "pdf_url": None,
                    "last_updated": 0
                }

        raise HTTPException(
            status_code=404, 
            detail=f"Draft not found for session {session_id}. Path checked: {draft_path}"
        )
        
    with open(draft_path, "r", encoding="utf-8") as f:
        content = f.read()
    
    # Check for fixed PDF location
    pdf_url = None
    if pdf_path.exists():
        # Use the actual folder name found in session_dir to construct the URL
        actual_folder = session_dir.name
        pdf_url = f"/outputs/{actual_folder}/final_report.pdf".replace("\\", "/")
        logger.info(f"Found PDF at: {pdf_url}")
    
    # Look for images in session directory (excluding subdirectories)
    images = []
    if session_dir.exists():
        for ext in ["*.png", "*.jpg", "*.jpeg"]:
            images.extend([f.name for f in session_dir.glob(ext) if f.is_file()])
            
    return {
        "session_id": session_id,
        "markdown": content,
        "images": images,
        "pdf_url": pdf_url,
        "last_updated": os.path.getmtime(str(draft_path))
    }

@router.post("/{session_id}/save")
async def save_draft(session_id: str, request: UpdateDraftRequest):
    """Saves changes to the markdown draft."""
    root_dir = Path(__file__).resolve().parents[3]
    draft_path = root_dir / "outputs" / f"session_{session_id}" / "draft_report.md"
    os.makedirs(draft_path.parent, exist_ok=True)
    
    with open(draft_path, "w", encoding="utf-8") as f:
        f.write(request.markdown)
        
    return {"status": "saved", "path": str(draft_path)}

@router.post("/{session_id}/compile")
async def compile_draft(session_id: str, request: CompileRequest):
    """Triggers compilation of the provided MD to PDF."""
    logger.info(f"--- Starting compilation request for session {session_id} ---")
    
    # Check if system is busy with another review generation
    # Use dependency injection pattern manually since we are inside the endpoint logic
    from app.core.dependencies import get_review_service
    review_service = get_review_service()
    
    if review_service.lock.locked():
        logger.warning("Compilation rejected: System is busy with another SLR generation")
        raise HTTPException(
            status_code=409, 
            detail="SciMind está generando una revisión sistemática. Por favor espera e intenta nuevamente."
        )
    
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
            # Find the actual directory where the PDF was saved
            root_dir = Path(__file__).resolve().parents[3]
            possible_dirs = [f"session_{session_id}", f"graph_{session_id}", session_id]
            actual_folder = f"session_{session_id}" # Default
            for d in possible_dirs:
                if (root_dir / "outputs" / d / "final_report.pdf").exists():
                    actual_folder = d
                    break
            
            pdf_url = f"/outputs/{actual_folder}/final_report.pdf".replace("\\", "/")
            logger.info(f"Compilation successful: {pdf_url}")
            return {"status": "success", "pdf_url": pdf_url}
        
        # Error handling
        error_msg = result.get("message") if isinstance(result, dict) else "Unknown compilation error"
        logger.error(f"Compilation failed: {error_msg}")
        raise HTTPException(status_code=500, detail=f"LaTeX Error: {error_msg}")
            
    except Exception as e:
        logger.exception("Unexpected error in compile_draft")
        raise HTTPException(status_code=500, detail=f"Server Error: {str(e)}")
