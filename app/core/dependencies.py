import os
import asyncio
from app.repositories.session_repository import session_repo
from app.repositories.vector_repository import PostgresVectorRepository
from app.core.embedding_provider import NVIDIAEmbeddingProvider
from app.services.rerank_service import LLMReranker
from app.services.rag_service import RAGService
from app.services.session_service import SessionService
from app.services.protocol_service import ProtocolService
from app.services.search_orchestrator import SearchOrchestrator
from app.services.review_service import ReviewService

# Shared Lock for generation
_generation_lock = asyncio.Lock()

def get_session_repository():
    return session_repo

def get_vector_repository():
    return PostgresVectorRepository(os.getenv("POSTGRES_URL"))

def get_embedding_provider():
    return NVIDIAEmbeddingProvider()

def get_reranker():
    return LLMReranker()

def get_session_service():
    return SessionService(get_session_repository())

def get_protocol_service():
    return ProtocolService(get_session_repository())

def get_search_orchestrator():
    return SearchOrchestrator(get_session_repository())

def get_review_service():
    return ReviewService(get_session_repository(), _generation_lock)

def get_rag_service():
    return RAGService(
        vector_repo=get_vector_repository(),
        embedding_provider=get_embedding_provider(),
        reranker=get_reranker()
    )
