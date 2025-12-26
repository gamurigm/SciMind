import requests
import os
from ..nim_client import get_parse_client, MODELS

def parser_node(state: dict):
    print("--- Parser Agent: Fetching & Structuring ---")
    papers = state.get("papers", [])
    
    # Ensure directory
    os.makedirs("downloads", exist_ok=True)
    
    for paper in papers:
        # Process approved papers that haven't been parsed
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
                
                # 2. Invoke Nemotron Parse
                # Note: Nemotron Parse typically requires an image or file upload. 
                # Since we are in a text-based workflow for now without PDF rendering tools, 
                # we will simulate the parsing step or prepare it for the future image-based call.
                
                print(f"Calling Nemotron Parse for {filename}...")
                # TODO: Implement PDF-to-Image conversion here if using the Image API endpoint.
                # For now, we mock the content extraction to proceed to writing.
                
                # Mocked content for prototype flow
                paper["content"] = f"Full content of {paper['title']} would be extracted here by nemotron-parse. Includes methods, results, and discussion."
                paper["structure_data"] = {"sections": ["Introduction", "Methods", "Results"]}
                
            except Exception as e:
                print(f"Parser error for {paper['title']}: {e}")
    
    return {
        "papers": papers,
        "current_step": "write"
    }
