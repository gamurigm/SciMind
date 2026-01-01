"""
Writer Agent - LangChain/LangGraph Node for SLR drafting.
Refactored to use WriterService.
"""
import logging
from typing import Any, Dict
from app.services.writer_service import writer_service

logger = logging.getLogger("scimind.agents.writer")

async def writer_node(state: Any) -> Dict[str, Any]:
    """
    LangGraph node that generates the final SLR report (Markdown and PDF).
    Delegates all business logic to WriterService.
    """
    logger.info("--- Writer Agent: Generating Report ---")
    
    try:
        # Call the service to handle the heavy lifting
        result = await writer_service.generate_report(state)
        
        if "error" in result:
            logger.error(f"Writer Service Error: {result['error']}")
            return {
                "draft_sections": {"Error": result["error"]},
                "current_step": "complete"
            }
            
        logger.info("--- Report Generation Successful ---")
        return result
        
    except Exception as e:
        logger.error(f"Critic writer agent error: {str(e)}", exc_info=True)
        return {
            "draft_sections": {"Error": f"Internal processing error: {str(e)}"},
            "current_step": "complete"
        }
