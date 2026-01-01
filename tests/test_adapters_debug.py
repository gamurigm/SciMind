
import asyncio
import os
from search_adapters.arxiv_adapter import ArxivAdapter
from search_adapters.semantic_scholar_adapter import SemanticScholarAdapter
from search_adapters.google_scholar_adapter import GoogleScholarAdapter
from dotenv import load_dotenv

load_dotenv()

async def test():
    query = "Machine Learning Cybersecurity"
    print(f"Testing ArXiv with query: {query}")
    arxiv = ArxivAdapter()
    results = await arxiv.search(query)
    print(f"ArXiv found {len(results)} papers")
    if results:
        print(f"Sample: {results[0].title}")

    print(f"\nTesting Semantic Scholar with query: {query}")
    ss = SemanticScholarAdapter()
    results = await ss.search(query)
    print(f"Semantic Scholar found {len(results)} papers")
    if results:
        print(f"Sample: {results[0].title}")

    if os.getenv("SERPAPI_KEY"):
        print(f"\nTesting Google Scholar with query: {query}")
        gs = GoogleScholarAdapter()
        results = await gs.search(query)
        print(f"Google Scholar found {len(results)} papers")
        if results:
            print(f"Sample: {results[0].title}")
    else:
        print("\nSkipping Google Scholar (no API key)")

if __name__ == "__main__":
    asyncio.run(test())
