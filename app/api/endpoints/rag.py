from fastapi import APIRouter, HTTPException, Body
from typing import List, Optional, Union
from pydantic import BaseModel
from app.services.rag_service import rag_service

router = APIRouter(prefix="/v1", tags=["RAG"])

class EmbeddingRequest(BaseModel):
    input: Union[str, List[str]]
    model: Optional[str] = "nvidia/llama-3.2-nemoretriever-300m-embed-v2"
    input_type: Optional[str] = "query"
    encoding_format: Optional[str] = "float"
    truncate: Optional[str] = "NONE"

@router.post("/embeddings")
async def create_embeddings(request: EmbeddingRequest):
    """
    OpenAI-compatible embeddings endpoint.
    Converts input text to vector embeddings using NVIDIA NIM.
    """
    texts = [request.input] if isinstance(request.input, str) else request.input
    
    if not texts:
        raise HTTPException(status_code=400, detail="Input cannot be empty")

    try:
        embeddings = await rag_service.get_embeddings(texts, input_type=request.input_type)
        
        data = []
        for i, emb in enumerate(embeddings):
            data.append({
                "object": "embedding",
                "index": i,
                "embedding": emb
            })
            
        return {
            "object": "list",
            "data": data,
            "model": request.model,
            "usage": {"prompt_tokens": 0, "total_tokens": 0} 
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"NVIDIA NIM Error: {str(e)}")

@router.post("/retrieve")
async def retrieve_context(
    query: str = Body(...),
    session_id: str = Body(...),
    limit: int = Body(8)
):
    """
    Endpoint to retrieve relevant context using a Hybrid RAG strategy.
    Combines Vector Similarity with Knowledge Graph traversal for deep context.
    """
    try:
        results = await rag_service.retrieve(query, session_id, limit)
        return {
            "query": query,
            "session_id": session_id,
            "results": results,
            "count": len(results)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
