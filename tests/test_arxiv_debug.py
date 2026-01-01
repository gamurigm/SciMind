
import arxiv
from dotenv import load_dotenv

load_dotenv()

def test_arxiv():
    print("Testing ArXiv direct with year...")
    client = arxiv.Client()
    search = arxiv.Search(
        query="Machine Learning",
        max_results=10,
        sort_by=arxiv.SortCriterion.Relevance
    )
    results = list(client.results(search))
    print(f"Found {len(results)} results")
    for r in results:
        print(f" - {r.title} | Published: {r.published} (Year: {r.published.year})")

if __name__ == "__main__":
    test_arxiv()
