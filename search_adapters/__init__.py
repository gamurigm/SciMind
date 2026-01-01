# Search Adapters for SciMind
# Each adapter provides access to a different academic search source

from .base_adapter import SearchSourceAdapter
from .arxiv_adapter import ArxivAdapter
from .google_scholar_adapter import GoogleScholarAdapter
from .semantic_scholar_adapter import SemanticScholarAdapter
from .scopus_adapter import ScopusAdapter

__all__ = [
    "SearchSourceAdapter",
    "ArxivAdapter", 
    "GoogleScholarAdapter",
    "SemanticScholarAdapter",
    "ScopusAdapter",
]
