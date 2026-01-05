from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional

from app.services.scrapers.custom_scraper_service import custom_scraper
from app.repositories.session_repository import session_repo

router = APIRouter()

class ScrapeRequest(BaseModel):
    session_id: str
    url: str

class ScrapeResponse(BaseModel):
    success: bool
    paper: dict

@router.post("/api/scrape-custom-url", response_model=ScrapeResponse)
async def scrape_custom_url(req: ScrapeRequest):
    """
    Scrapes a user-provided URL using the 'Scrapper Supremo' engine and adds it to the session.
    """
    try:
        # 1. Scrape
        paper_data = await custom_scraper.scrape_url(req.url)
        
        # 2. Add to Session
        session = session_repo.get_by_id(req.session_id)
        if not session:
             raise HTTPException(status_code=404, detail="Session not found")
        
        # Ensure 'papers' list exists
        if "papers" not in session:
            session["papers"] = []
            
        # Add to session papers
        session["papers"].append(paper_data)
        
        # Update repo
        session_repo.update(req.session_id, session)
        
        return {"success": True, "paper": paper_data}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
