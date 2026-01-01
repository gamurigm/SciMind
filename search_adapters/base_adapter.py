"""
Base Search Adapter - Abstract interface for all search sources.
"""
from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any
from app.schemas import Paper, SearchSource


class SearchSourceAdapter(ABC):
    """Abstract base class for academic search sources."""
    
    source: SearchSource
    
    @abstractmethod
    async def search(
        self, 
        query: str, 
        max_results: int = 10,
        date_range: Optional[tuple] = None
    ) -> List[Paper]:
        """
        Execute a search and return papers.
        
        Args:
            query: Search query in the source's syntax
            max_results: Maximum number of results to return
            date_range: Optional (start_year, end_year) tuple
            
        Returns:
            List of Paper objects
        """
        pass
    
    @abstractmethod
    def get_syntax_help(self) -> str:
        """Return help text explaining this source's query syntax."""
        pass
    
    @abstractmethod
    def validate_query(self, query: str) -> tuple[bool, str]:
        """
        Validate a query string for this source.
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        pass
    
    def get_source_name(self) -> str:
        """Return human-readable source name."""
        return self.source.value.replace("_", " ").title()
