from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from app.services.research_service import research_service

router = APIRouter(prefix="/api", tags=["Knowledge Graph"])

class GenerateGraphRequest(BaseModel):
    session_id: str

class GenerateGraphResponse(BaseModel):
    session_id: str
    status: str
    graph_session_id: Optional[str] = None
    papers_processed: int
    result_synthesis: str = ""
    pdf_filename: Optional[str] = None
    message: str

@router.post("/generate-graph", response_model=GenerateGraphResponse)
async def generate_knowledge_graph(request: GenerateGraphRequest):
    """Triggers the full execution graph for knowledge synthesis."""
    try:
        import logging
        logger = logging.getLogger("scimind.api.graph")
        logger.info(f"Received generate-graph request for session: {request.session_id}")
        
        result = await research_service.generate_knowledge_graph(request.session_id)
        return GenerateGraphResponse(
            session_id=request.session_id,
            status=result["status"],
            graph_session_id=result["graph_session_id"],
            papers_processed=result["papers_processed"],
            result_synthesis=result["result_synthesis"],
            pdf_filename=result["pdf_filename"],
            message="Knowledge graph generated and synthesis complete."
        )
    except ValueError as e:
        import logging
        logger = logging.getLogger("scimind.api.graph")
        logger.error(f"ValueError in generate-graph: {e}")
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        import logging
        import traceback
        logger = logging.getLogger("scimind.api.graph")
        logger.error(f"Unexpected error in generate-graph: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Graph generation failed: {str(e)}")
