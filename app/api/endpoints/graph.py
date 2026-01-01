from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional
from app.core.dependencies import get_review_service
from app.services.review_service import ReviewService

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
async def generate_knowledge_graph(
    request: GenerateGraphRequest,
    service: ReviewService = Depends(get_review_service)
):
    """Triggers the full execution graph for knowledge synthesis."""
    try:
        import logging
        logger = logging.getLogger("scimind.api.graph")
        logger.info(f"Received generate-graph request for session: {request.session_id}")
        
        result = await service.run_review(request.session_id)
        
        # PDF filename extraction logic moved here or kept in result?
        # In ResearchService it was using glob.
        import glob
        import os
        pdf_files = glob.glob(os.path.join("outputs", f"SLR_Report_{request.session_id}_*.pdf"))
        pdf_filename = os.path.basename(max(pdf_files, key=os.path.getctime)) if pdf_files else None

        return GenerateGraphResponse(
            session_id=request.session_id,
            status=result["status"],
            graph_session_id=result["graph_session_id"],
            papers_processed=result["papers_processed"],
            result_synthesis=result.get("result_synthesis", ""),
            pdf_filename=pdf_filename,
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
