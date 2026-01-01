import asyncio
import os
from dotenv import load_dotenv
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)

# Load .env
load_dotenv()

from search_adapters.scopus_adapter import ScopusAdapter

async def test_scopus():
    query = "deep learning cybersecurity"
    
    print("--- Testing Scopus Adapter ---")
    scopus = ScopusAdapter()
    scopus.headless = True # Keep it headless for background test
    
    try:
        papers = await scopus.search(query, max_results=3)
        print(f"Scopus found {len(papers)} papers")
        for p in papers:
            print(f" - Title: {p.title}")
            print(f"   URL: {p.url}")
            print(f"   Year: {p.year}")
            print(f"   Authors: {p.authors}")
    except Exception as e:
        print(f"Scopus search failed: {e}")

if __name__ == "__main__":
    asyncio.run(test_scopus())
