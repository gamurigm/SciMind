from .model_factory import ModelFactory
from .embedding_provider import NVIDIAEmbeddingProvider
from .interfaces import (
    ISessionRepository, 
    IEmbeddingProvider, 
    IReranker, 
    IVectorRepository
)

# Relink the execution graph from legacy until fully migrated
# Both ReviewService and ResearchService expect create_execution_graph here.
try:
    from app.core_legacy import create_execution_graph, create_graph, create_planning_only_graph
except ImportError:
    # Try relative import if called from within package context where app might not be in path
    try:
        from ..core_legacy import create_execution_graph, create_graph, create_planning_only_graph
    except (ImportError, ValueError):
        create_execution_graph = None
        create_graph = None
        create_planning_only_graph = None

__all__ = [
    "ModelFactory",
    "NVIDIAEmbeddingProvider",
    "ISessionRepository",
    "IEmbeddingProvider",
    "IReranker",
    "IVectorRepository",
    "create_execution_graph",
    "create_graph",
    "create_planning_only_graph"
]
