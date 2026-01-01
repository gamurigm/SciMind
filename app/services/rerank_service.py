import json
import logging
from typing import List, Dict, Any
from app.core.interfaces import IReranker
from nim_client import ModelClientFactory, MODELS

logger = logging.getLogger("scimind.services.rerank")

class LLMReranker(IReranker):
    """
    LLM-based implementation of IReranker.
    """
    
    def __init__(self, model_name: str = None):
        self.client = ModelClientFactory.create_async_client("screening")
        self.model = model_name or MODELS["screening"]

    async def rerank(self, query: str, candidates: List[Dict[str, Any]], top_k: int = 5) -> List[Dict[str, Any]]:
        if not candidates: return []
        
        docs_text = ""
        for i, doc in enumerate(candidates[:10]):
            docs_text += f"\n[DOC_{i}] Title: {doc.get('title', 'N/A')}\nContent: {doc.get('content', '')[:500]}\n"
        
        prompt = f"QUERY: \"{query}\"\nCANDIDATE DOCUMENTS:\n{docs_text}\nScore each document's relevance from 0.0 to 1.0. Return JSON array: [{{'doc_id': 0, 'score': 0.95}}]"
        
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "Return only valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1
            )
            llm_output = response.choices[0].message.content.strip()
            # Basic JSON extraction
            if "```json" in llm_output: llm_output = llm_output.split("```json")[1].split("```")[0].strip()
            scores = json.loads(llm_output)
            
            score_map = {s["doc_id"]: s["score"] for s in scores}
            for i, doc in enumerate(candidates[:10]):
                doc["llm_score"] = float(score_map.get(i, 0.5))
                doc["combined_score"] = doc.get("similarity", 0.5) * 0.4 + doc["llm_score"] * 0.6
                
            return sorted(candidates, key=lambda x: x.get("combined_score", 0), reverse=True)[:top_k]
        except Exception as e:
            logger.error(f"Reranking error: {e}")
            return candidates[:top_k]
