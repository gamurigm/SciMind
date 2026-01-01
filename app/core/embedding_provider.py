import logging
from typing import List
from app.core.interfaces import IEmbeddingProvider
from nim_client import ModelClientFactory, MODELS

logger = logging.getLogger("scimind.core.embedding")

class NVIDIAEmbeddingProvider(IEmbeddingProvider):
    """
    NVIDIA NIM implementation of IEmbeddingProvider.
    """
    
    def __init__(self, model_name: str = None):
        self.client = ModelClientFactory.create_async_client("embedding")
        self.model = model_name or MODELS["embedding"]

    async def get_embeddings(self, texts: List[str], input_type: str = "query") -> List[List[float]]:
        if not texts: return []
        
        nv_input_type = "query" if input_type == "query" else "passage"
        try:
            response = await self.client.embeddings.create(
                input=texts,
                model=self.model,
                extra_body={"input_type": nv_input_type, "truncate": "NONE"}
            )
            return [item.embedding for item in response.data]
        except Exception as e:
            logger.error(f"Embedding error: {e}")
            raise e
