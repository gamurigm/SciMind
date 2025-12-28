import requests
import os
import asyncio
from concurrent.futures import ThreadPoolExecutor
from nim_client import get_parse_client, MODELS

async def parser_node(state: dict):
    print("--- Parser Agent: Fetching & Structuring (Async) ---")
    if isinstance(state, dict):
        papers = state.get("papers", [])
    else:
        papers = state.papers
    
    # Ensure papers are dicts
    papers = [p.model_dump() if not isinstance(p, dict) else p for p in papers]
    
    # Ensure directory
    os.makedirs("downloads", exist_ok=True)
    
    loop = asyncio.get_running_loop()
    
    def download_and_mock_parse(paper):
        # Blocking I/O operation
        if paper.get("status") == "approved" and not paper.get("content"):
            url = paper.get("url")
            
            # Handle Arxiv URL
            if "arxiv.org" in url and "abs" in url:
                url = url.replace("/abs/", "/pdf/")
            if not url.endswith(".pdf"):
                url += ".pdf"
                
            try:
                # 1. Download PDF
                print(f"Downloading {paper['title']} from {url}...")
                response = requests.get(url, timeout=30)
                filename = "".join(x for x in paper['title'] if x.isalnum())[:20] + ".pdf"
                path = os.path.join("downloads", filename)
                
                with open(path, "wb") as f:
                    f.write(response.content)
                
                # 2. Invoke Nemotron Parse (Mocked for now)
                print(f"Calling Nemotron Parse for {filename}...")
                
                # Mocked content
                paper["content"] = f"Full content of {paper['title']} would be extracted here by nemotron-parse. Includes methods, results, and discussion."
                paper["structure_data"] = {"sections": ["Introduction", "Methods", "Results"]}
                
            except Exception as e:
                print(f"Parser error for {paper['title']}: {e}")
        return paper

    with ThreadPoolExecutor(max_workers=3) as executor:
        # Create tasks
        tasks = []
        for p in papers:
            if p.get("status") == "approved" and not p.get("content"):
                tasks.append(loop.run_in_executor(executor, download_and_mock_parse, p))
            else:
                # If no need to process, just return as is (wrapped in task result)
                f = loop.create_future()
                f.set_result(p)
                tasks.append(f)
                
        processed_papers = await asyncio.gather(*tasks)
    
    # Re-assemble the papers list preserving order
    # Note: processed_papers corresponds 1-to-1 with the loop tasks
    
    return {
        "papers": list(processed_papers),
        "current_step": "write"
    }
