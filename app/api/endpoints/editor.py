from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
import os
import glob
from app.services.writer_service import writer_service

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
    # Assuming draft.md is in specific location as defined in WriterService
    draft_path = os.path.join("outputs", f"session_{session_id}", "draft_report.md")
    
    if not os.path.exists(draft_path):
        raise HTTPException(status_code=404, detail="Draft not found. Make sure Research Process reached Write stage.")
        
    with open(draft_path, "r", encoding="utf-8") as f:
        content = f.read()
        
    # List images
    assets_dir = os.path.join("outputs", f"session_{session_id}")
    images = []
    if os.path.exists(assets_dir):
        for ext in ["*.png", "*.jpg", "*.jpeg"]:
            images.extend([os.path.basename(p) for p in glob.glob(os.path.join(assets_dir, ext))])
            
    return {
        "session_id": session_id,
        "markdown": content,
        "images": images,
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
    try:
        # First save the draft state
        await save_draft(session_id, UpdateDraftRequest(markdown=request.markdown, session_id=session_id))
        
        # Then compile
        result = await writer_service.compile_from_markdown(
            session_id=session_id, 
            markdown_content=request.markdown, 
            title=request.title or "SLR Report"
        )
        
        if result.get("status") == "ok":
             return {"status": "success", "pdf_url": f"/outputs/{os.path.basename(os.path.dirname(result['pdf']))}/{os.path.basename(result['pdf'])}".replace("\\", "/")}
        else:
            raise HTTPException(status_code=500, detail="Compilation failed. Check logs.")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
