import asyncio
import os
import logging
from app.services.pdf_service import pdf_service

# Configure logging
logging.basicConfig(level=logging.INFO)

async def test_pdf_workflow():
    session_id = "test_session_scihub"
    
    # 1. Test Direct Download (Arxiv)
    print("\n[1] Testing Direct Download (Arxiv)...")
    paper_arxiv = {
        "url": "https://arxiv.org/abs/1706.03762", # Attention Is All You Need
        "title": "Attention Is All You Need",
        "doi": "10.48550/arXiv.1706.03762" # Arxiv DOI
    }
    
    status, result = await pdf_service.process_paper(session_id, paper_arxiv)
    print(f"Status: {status}")
    print(f"Result: {result}")
    
    if status != "success":
        print("!! Arxiv download failed.")
    
    # 2. Test DB Retrieval (Cache Hit)
    print("\n[2] Testing DB Cache (should be instant)...")
    status_2, result_2 = await pdf_service.process_paper(session_id, paper_arxiv)
    print(f"Status: {status_2}")
    print(f"Result: {result_2}")
    
    if result_2.get("source") != "cache":
        print("!! Cache miss occurred (unexpected).")
        
    # 3. Test SciHub Fallback (Optional - might fail if blocked)
    print("\n[3] Testing SciHub Fallback (this might fail due to blocking)...")
    # Finding a DOI that is likely on SciHub but not open access easily
    # Using a classic one: "10.1038/nature14539" (Deep Learning review by LeCun)
    paper_paywall = {
        "url": "https://www.nature.com/articles/nature14539", # Paywalled
        "doi": "10.1038/nature14539", 
        "title": "Deep Learning Nature Review"
    }
    
    # Force process (skip url download check or mock it failing?)
    # The service will try URL first. Nature will return HTML, not PDF.
    # Validate PDF will fail on HTML content, so it should fall back to SciHub!
    
    status_3, result_3 = await pdf_service.process_paper(session_id, paper_paywall)
    print(f"Status: {status_3}")
    print(f"Result: {result_3}")

if __name__ == "__main__":
    asyncio.run(test_pdf_workflow())
