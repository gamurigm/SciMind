import asyncio
import os
from dotenv import load_dotenv

# Load .env
load_dotenv()

from search_adapters.arxiv_adapter import ArxivAdapter
from search_adapters.google_scholar_adapter import GoogleScholarAdapter
from search_adapters.semantic_scholar_adapter import SemanticScholarAdapter

async def test_search():
    query = "deep learning cybersecurity"
    
    print("--- Testing Arxiv ---")
    arxiv = ArxivAdapter()
    papers = await arxiv.search(query, max_results=2)
    print(f"Arxiv found {len(papers)} papers")
    for p in papers:
        print(f" - {p.title}")
        
    print("\n--- Testing Google Scholar (SerpApi) ---")
    try:
        gs = GoogleScholarAdapter()
        papers = await gs.search(query, max_results=2)
        print(f"Google Scholar found {len(papers)} papers")
        for p in papers:
            print(f" - {p.title}")
    except Exception as e:
        print(f"Google Scholar failed: {e}")
        
    print("\n--- Testing Semantic Scholar ---")
    ss = SemanticScholarAdapter()
    papers = await ss.search(query, max_results=2)
    print(f"Semantic Scholar found {len(papers)} papers")
    for p in papers:
        print(f" - {p.title}")

if __name__ == "__main__":
    asyncio.run(test_search())
