"""
Google Scholar Adapter - Uses SerpAPI for search.
"""
import os
from typing import List, Optional
from serpapi import GoogleSearch
from search_adapters.base_adapter import SearchSourceAdapter
from app.schemas import Paper, SearchSource, PaperStatus
import uuid

class GoogleScholarAdapter(SearchSourceAdapter):
    """Adapter for Google Scholar using SerpAPI."""
    
    source = SearchSource.GOOGLE_SCHOLAR
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("SERPAPI_KEY", "")
        if not self.api_key:
            raise ValueError("SERPAPI_KEY not found in environment variables")
    
    async def search(
        self, 
        query: str, 
        max_results: int = 10,
        date_range: Optional[tuple] = None
    ) -> List[Paper]:
        """Search Google Scholar via SerpAPI."""
        papers = []
        
        params = {
            "engine": "google_scholar",
            "q": query,
            "api_key": self.api_key,
            "num": min(max_results, 20),  # SerpAPI limit per page
            "hl": "en",
        }
        
        # Add date range if specified
        if date_range:
            params["as_ylo"] = date_range[0]  # Year low
            params["as_yhi"] = date_range[1]  # Year high
        
        try:
            search = GoogleSearch(params)
            results = search.get_dict()
            
            organic_results = results.get("organic_results", [])
            
            for result in organic_results[:max_results]:
                paper = Paper(
                    id=str(uuid.uuid4())[:8],
                    title=result.get("title", ""),
                    url=result.get("link", ""),
                    abstract=result.get("snippet", ""),
                    authors=self._parse_authors(result.get("publication_info", {}).get("authors", [])),
                    year=self._extract_year(result.get("publication_info", {}).get("summary", "")),
                    source=SearchSource.GOOGLE_SCHOLAR,
                    status=PaperStatus.PENDING,
                )
                papers.append(paper)
                
        except Exception as e:
            print(f"Google Scholar search error: {e}")
            
        return papers
    
    def _parse_authors(self, authors_info: list) -> List[str]:
        """Extract author names from SerpAPI author info."""
        if isinstance(authors_info, list):
            return [a.get("name", "") for a in authors_info if isinstance(a, dict)]
        return []
    
    def _extract_year(self, summary: str) -> Optional[int]:
        """Extract publication year from summary string."""
        import re
        match = re.search(r'\b(19|20)\d{2}\b', summary)
        if match:
            return int(match.group())
        return None
    
    def get_syntax_help(self) -> str:
        return '''
## Google Scholar Query Syntax

- **Exact phrases**: Use quotes "machine learning"
- **OR operator**: (AI OR "artificial intelligence")  
- **Exclude terms**: -review -survey
- **Author search**: author:"John Smith"
- **Publication**: source:"IEEE"

### Examples:
- "deep learning" cybersecurity -review
- ("machine learning" OR "neural network") security
'''
    
    def validate_query(self, query: str) -> tuple:
        """Basic validation for Google Scholar queries."""
        if not query or len(query.strip()) < 3:
            return (False, "Query too short")
        if query.count('"') % 2 != 0:
            return (False, "Unbalanced quotes")
        return (True, "")
