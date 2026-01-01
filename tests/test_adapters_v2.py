
import asyncio
import os
import sys
from pathlib import Path

# Add the current directory to sys.path so we can use absolute imports
current_dir = str(Path(__file__).parent.absolute())
if current_dir not in sys.path:
    sys.path.append(current_dir)

# Mock the schemas relative import if necessary, or just import from top level
# Since we are in the root, we can import from schemas
from schemas import Paper, SearchSource, PaperStatus
import search_adapters.arxiv_adapter as arxiv_module
import search_adapters.semantic_scholar_adapter as ss_module
import search_adapters.google_scholar_adapter as gs_module

# Patch the relative imports in the modules if they fail
# (This is a bit hacky but works for standalone testing)

async def test():
    query = "Large Language Models"
    print(f"Testing ArXiv with query: {query}")
    try:
        arxiv = arxiv_module.ArxivAdapter()
        results = await arxiv.search(query)
        print(f"ArXiv found {len(results)} papers")
        for p in results[:2]:
            print(f" - {p.title} ({p.year})")
    except Exception as e:
        print(f"ArXiv Error: {e}")

    print(f"\nTesting Semantic Scholar with query: {query}")
    try:
        ss = ss_module.SemanticScholarAdapter()
        results = await ss.search(query)
        print(f"Semantic Scholar found {len(results)} papers")
        for p in results[:2]:
            print(f" - {p.title} ({p.year})")
    except Exception as e:
        print(f"Semantic Scholar Error: {e}")

    serpapi_key = os.getenv("SERPAPI_KEY")
    if serpapi_key:
        print(f"\nTesting Google Scholar with query: {query}")
        try:
            gs = gs_module.GoogleScholarAdapter()
            results = await gs.search(query)
            print(f"Google Scholar found {len(results)} papers")
            for p in results[:2]:
                print(f" - {p.title} ({p.year})")
        except Exception as e:
            print(f"Google Scholar Error: {e}")
    else:
        print("\nSkipping Google Scholar (no API key)")

if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()
    asyncio.run(test())
