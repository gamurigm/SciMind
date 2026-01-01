
import arxiv
import os
from dotenv import load_dotenv

load_dotenv()

def test_arxiv():
    print("Testing ArXiv direct...")
    client = arxiv.Client()
    search = arxiv.Search(
        query="Large Language Models",
        max_results=5,
        sort_by=arxiv.SortCriterion.Relevance
    )
    results = list(client.results(search))
    print(f"Found {len(results)} results")
    for r in results:
        print(f" - {r.title}")

if __name__ == "__main__":
    test_arxiv()
