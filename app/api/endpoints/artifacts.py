from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any, Optional
from app.repositories.session_repository import session_repo
from app.schemas import Artifact, ArtifactStatus
from app.services.latex_service import generate_and_compile_pdf, sanitize_markdown_to_latex
import datetime
import uuid
import re

router = APIRouter(prefix="/api/artifacts", tags=["Artifacts"])

@router.get("/{session_id}", response_model=List[Artifact])
async def list_artifacts(session_id: str):
    """List all editable artifacts for a session."""
    session = session_repo.get_by_id(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session.get("artifacts", [])

@router.post("/{session_id}")
async def create_artifact(session_id: str, artifact: Artifact):
    """Register a new editable artifact."""
    session = session_repo.get_by_id(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    artifacts = session.get("artifacts", [])
    # De-duplicate or just append
    artifacts.append(artifact.model_dump())
    session["artifacts"] = artifacts
    session_repo.save(session_id, session)
    return {"status": "created", "id": artifact.id}

@router.post("/{session_id}/compile")
async def compile_final_document(session_id: str):
    """Assemble all approved artifacts and compile the final PDF."""
    session = session_repo.get_by_id(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
        
    artifacts = session.get("artifacts", [])
    if not artifacts:
        # Fallback to current synthesis if no artifacts exist
        content = session.get("result_synthesis", "")
    else:
        # Sort artifacts (we might want a defined order, for now by creation or metadata if present)
        # Assuming they were added in order
        content = ""
        for art in artifacts:
            # Only include approved or if it's the only ones we have
            content += f"## {art['section']}\n\n{art['user_text']}\n\n"

    # Convert Markdown to LaTeX
    latex_content = sanitize_markdown_to_latex(content)
    
    # Generate BibTeX from papers
    papers = session.get("papers", [])
    bib_entries = []
    for i, p in enumerate(papers):
        authors = p.get("authors", [])
        if isinstance(authors, str): authors = [authors]
        primary_author = re.sub(r'[^a-zA-Z0-9]', '', str(authors[0] if authors else "Paper").split(',')[0].split(' ')[0])
        year = str(p.get("year") or "2024")
        bib_key = f"{primary_author}{year}_{i}"
        authors_bib = " and ".join(authors)
        title_latex = p.get("title", "").replace("&", r"\\&").replace("$", r"\\$").replace("%", r"\\%").replace("_", r"\\_").replace("#", r"\\#")
        url = p.get("url", "")
        bib_entries.append(f"@electronic{{{bib_key},\n  author = {{{authors_bib}}},\n  title = {{{{{title_latex}}}}},\n  year = {{{year}}},\n  url = {{{url}}}\n}}")
    
    bib_content = "\n\n".join(bib_entries)
    
    # Compile
    res = generate_and_compile_pdf(
        session_id=session_id,
        title=session.get("protocol", {}).get("research_title", "SLR Report"),
        author="SciMind Multi-Agent System",
        latex_content=latex_content,
        bib_content=bib_content
    )
    
    if res.get("status") == "ok":
        # Update session with new PDF path
        # Assuming we want to track it
        return {"status": "success", "pdf_url": f"/outputs/{re.sub(r'.*outputs.', '', res.get('pdf'))}"}
    else:
        raise HTTPException(status_code=500, detail="Error during LaTeX compilation.")


@router.put("/{session_id}/{artifact_id}")
async def update_artifact(session_id: str, artifact_id: str, updates: Dict[str, Any]):
    """Update an existing artifact and track history."""
    session = session_repo.get_by_id(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    artifacts = session.get("artifacts", [])
    found = False
    for a in artifacts:
        if a["id"] == artifact_id:
            # OPTIMISTIC CONCURRENCY CHECK
            if "version" in updates and updates["version"] < a["version"]:
                raise HTTPException(
                    status_code=409, 
                    detail={
                        "message": "Conflict: Artifact has been updated by another process/tab.",
                        "current_version": a["version"],
                        "server_text": a["user_text"]
                    }
                )

            # Save history if text changed
            if "user_text" in updates and updates["user_text"] != a["user_text"]:
                a["history"].append({
                    "timestamp": datetime.datetime.now().isoformat(),
                    "text": a["user_text"],
                    "version": a["version"]
                })
                a["version"] += 1
            
            # Apply updates
            for key in ["user_text", "status", "section"]:
                if key in updates:
                    a[key] = updates[key]
            
            a["last_updated"] = datetime.datetime.now().isoformat()
            found = True
            break
            
    if not found:
        raise HTTPException(status_code=404, detail="Artifact not found")
    
    session["artifacts"] = artifacts
    session_repo.save(session_id, session)
    return {"status": "updated"}

@router.delete("/{session_id}/{artifact_id}")
async def delete_artifact(session_id: str, artifact_id: str):
    """Remove an artifact from tracking."""
    session = session_repo.get_by_id(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    artifacts = session.get("artifacts", [])
    initial_len = len(artifacts)
    artifacts = [a for a in artifacts if a["id"] != artifact_id]
    
    if len(artifacts) == initial_len:
        raise HTTPException(status_code=404, detail="Artifact not found")
        
    session["artifacts"] = artifacts
    session_repo.save(session_id, session)
    return {"status": "deleted"}

@router.post("/{session_id}/compile")
async def compile_final_document(session_id: str):
    """Assemble all approved artifacts and compile the final PDF."""
    session = session_repo.get_by_id(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
        
    artifacts = session.get("artifacts", [])
    if not artifacts:
        # Fallback to current synthesis if no artifacts exist
        content = session.get("result_synthesis", "")
    else:
        # Sort artifacts (we might want a defined order, for now by creation or metadata if present)
        # Assuming they were added in order
        content = ""
        for art in artifacts:
            # Only include approved or if it's the only ones we have
            content += f"## {art['section']}\n\n{art['user_text']}\n\n"

    # Convert Markdown to LaTeX
    latex_content = sanitize_markdown_to_latex(content)
    
    # Generate BibTeX from papers
    papers = session.get("papers", [])
    bib_entries = []
    for i, p in enumerate(papers):
        authors = p.get("authors", [])
        if isinstance(authors, str): authors = [authors]
        primary_author = re.sub(r'[^a-zA-Z0-9]', '', str(authors[0] if authors else "Paper").split(',')[0].split(' ')[0])
        year = str(p.get("year") or "2024")
        bib_key = f"{primary_author}{year}_{i}"
        authors_bib = " and ".join(authors)
        title_latex = p.get("title", "").replace("&", r"\&").replace("$", r"\$").replace("%", r"\%").replace("_", r"\_").replace("#", r"\#")
        url = p.get("url", "")
        bib_entries.append(f"@electronic{{{bib_key},\n  author = {{{authors_bib}}},\n  title = {{{{{title_latex}}}}},\n  year = {{{year}}},\n  url = {{{url}}}\n}}")
    
    bib_content = "\n\n".join(bib_entries)
    
    # Compile
    res = generate_and_compile_pdf(
        session_id=session_id,
        title=session.get("protocol", {}).get("research_title", "SLR Report"),
        author="SciMind Multi-Agent System",
        latex_content=latex_content,
        bib_content=bib_content
    )
    
    if res.get("status") == "ok":
        # Update session with new PDF path
        # Assuming we want to track it
        return {"status": "success", "pdf_url": f"/outputs/{re.sub(r'.*outputs.', '', res.get('pdf'))}"}
    else:
        raise HTTPException(status_code=500, detail="Error during LaTeX compilation.")
