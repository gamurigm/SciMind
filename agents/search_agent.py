import arxiv
from typing import List, Dict, Any

def search_node(state: Dict[str, Any]):
    """
    Executes search on Arxiv based on sub-questions.
    """
    print("--- Search Agent: Searching Arxiv ---")
    sub_questions = state.get("sub_questions", [])
    found_papers = []
    
    client = arxiv.Client()
    
    for q in sub_questions:
        # Simple query cleaning
        search_query = arxiv.Search(
            query = q,
            max_results = 2, # Keep low for prototype speed
            sort_by = arxiv.SortCriterion.Relevance
        )
        
        try:
            results = client.results(search_query)
            for result in results:
                paper = {
                    "title": result.title,
                    "url": result.pdf_url,
                    "abstract": result.summary.replace("\n", " "),
                    "authors": [a.name for a in result.authors],
                    "year": result.published.year,
                    "status": "pending",
                    "relevance_score": 0.0,
                    "relevance_reason": ""
                }
                
                # Check duplicates in current batch
                if not any(p['title'] == paper['title'] for p in found_papers):
                    found_papers.append(paper)
                    
        except Exception as e:
            print(f"Error searching for {q}: {e}")
            continue

    # Merge with existing papers (basic de-duplication)
    existing_papers = state.get("papers", [])
    existing_titles = {p['title'] for p in existing_papers} if existing_papers else set()
    
    new_papers = [p for p in found_papers if p['title'] not in existing_titles]
    
    print(f"Found {len(new_papers)} new papers.")
    
    return {
        "papers": existing_papers + new_papers if existing_papers else new_papers,
        "current_step": "screen"
    }
