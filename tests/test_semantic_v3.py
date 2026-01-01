import asyncio
import os
from dotenv import load_dotenv
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)

# Load .env
load_dotenv()

from search_adapters.semantic_scholar_adapter import SemanticScholarAdapter

async def test_semantic():
    query = "deep learning cybersecurity"
    
    print("--- Testing Semantic Scholar Selenium Adapter ---")
    ss = SemanticScholarAdapter()
    ss.headless = True 
    
    try:
        papers = await ss.search(query, max_results=3)
        print(f"Semantic Scholar found {len(papers)} papers")
        for p in papers:
            print(f" - Title: {p.title}")
            print(f"   URL: {p.url}")
            print(f"   Year: {p.year}")
            print(f"   Authors: {p.authors}")
            print(f"   Snippet: {p.abstract[:100]}...")
    except Exception as e:
        print(f"Semantic Scholar search failed: {e}")

if __name__ == "__main__":
    asyncio.run(test_semantic())
