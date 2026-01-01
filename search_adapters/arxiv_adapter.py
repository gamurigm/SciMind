"""
ArXiv Adapter - Refactored from existing search_agent.
"""
import arxiv
import asyncio
from typing import List, Optional
from concurrent.futures import ThreadPoolExecutor
from search_adapters.base_adapter import SearchSourceAdapter
from app.schemas import Paper, SearchSource, PaperStatus
import uuid


class ArxivAdapter(SearchSourceAdapter):
    """Adapter for ArXiv API."""
    
    source = SearchSource.ARXIV
    
    def __init__(self):
        self.client = arxiv.Client()
    
    async def search(
        self, 
        query: str, 
        max_results: int = 10,
        date_range: Optional[tuple] = None
    ) -> List[Paper]:
        """Search ArXiv using the arxiv library."""
        papers = []
        
        loop = asyncio.get_running_loop()
        
        def _do_search():
            search = arxiv.Search(
                query=query,
                max_results=max_results,
                sort_by=arxiv.SortCriterion.Relevance
            )
            return list(self.client.results(search))
        
        try:
            with ThreadPoolExecutor(max_workers=1) as executor:
                results = await loop.run_in_executor(executor, _do_search)
                
                for result in results:
                    # Check date range if specified
                    if date_range:
                        year = result.published.year
                        if year < date_range[0] or year > date_range[1]:
                            continue
                    
                    structure = {
                        "categories": result.categories,
                        "primary_category": result.primary_category,
                        "comment": result.comment
                    }
                    
                    paper = Paper(
                        id=str(uuid.uuid4())[:8],
                        title=result.title,
                        url=result.pdf_url,
                        abstract=result.summary.replace("\n", " "),
                        authors=[a.name for a in result.authors],
                        year=result.published.year,
                        doi=result.doi,
                        source=SearchSource.ARXIV,
                        status=PaperStatus.PENDING,
                        structure_data=structure
                    )
                    papers.append(paper)
                    
        except Exception as e:
            print(f"ArXiv search error: {e}")
            
        return papers
    
    def get_syntax_help(self) -> str:
        return '''
## ArXiv Query Syntax

### Fields:
- `ti:` - Title
- `abs:` - Abstract  
- `au:` - Author
- `cat:` - Category (e.g., cs.AI, cs.CR)
- `all:` - All fields

### Operators:
- `AND` - Both terms must match
- `OR` - Either term matches
- `ANDNOT` - Exclude term

### Examples:
- ti:"machine learning" AND abs:security
- cat:cs.CR AND ti:deep learning
- au:Goodfellow AND ti:adversarial
'''
    
    def validate_query(self, query: str) -> tuple:
        """Basic validation for ArXiv queries."""
        if not query or len(query.strip()) < 3:
            return (False, "Query too short")
        return (True, "")
