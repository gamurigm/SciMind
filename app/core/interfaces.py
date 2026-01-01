from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any, Tuple
from app.schemas import SLRProtocol, Paper

class ISessionRepository(ABC):
    @abstractmethod
    def get_by_id(self, session_id: str) -> Optional[Dict[str, Any]]: pass
    @abstractmethod
    def save(self, session_id: str, session_data: Dict[str, Any]) -> None: pass
    @abstractmethod
    def find_by_topic(self, topic: str) -> Optional[str]: pass
    @abstractmethod
    def list_all(self) -> List[Dict[str, Any]]: pass
    @abstractmethod
    def delete(self, session_id: str) -> bool: pass

class IEmbeddingProvider(ABC):
    @abstractmethod
    async def get_embeddings(self, texts: List[str], input_type: str = "query") -> List[List[float]]: pass

class IReranker(ABC):
    @abstractmethod
    async def rerank(self, query: str, candidates: List[Dict[str, Any]], top_k: int = 5) -> List[Dict[str, Any]]: pass

class IVectorRepository(ABC):
    @abstractmethod
    async def search(self, query_vector: List[float], limit: int = 10, metric: str = "cosine") -> List[Dict[str, Any]]: pass
    @abstractmethod
    async def store_segment(self, title: str, content: str, embedding: List[float], metadata: Dict[str, Any]) -> bool: pass
