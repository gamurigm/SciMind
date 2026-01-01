import asyncio
import os
from SciMind.agents.supervisor_agent import supervisor_node
from SciMind.agents.search_agent import search_node
from SciMind.agents.screener_agent import screener_node
from SciMind.agents.parser_agent import parser_node
from SciMind.agents.writer_agent import writer_node
from SciMind.schemas import ResearchState, Paper

async def test_supervisor():
    print("\n[TEST] Supervisor Agent")
    state = ResearchState(query="Quantum Computing for Finance")
    result = await supervisor_node(state)
    print("Plan approved status:", result["plan_approved"])
    print("Questions generated:", len(result["sub_questions"]))
    return result

async def test_search(questions):
    print("\n[TEST] Search Agent")
    state = {"sub_questions": questions[:2], "papers": []} # Test with 2 questions
    result = await search_node(state)
    print("Papers found:", len(result["papers"]))
    return result["papers"]

async def test_screener(papers):
    print("\n[TEST] Screener Agent")
    # Mock papers dict based on Pydantic dump
    state = {"papers": papers, "query": "Quantum Computing for Finance"}
    result = await screener_node(state)
    approved = [p for p in result["papers"] if p["status"] == "approved"]
    print(f"Papers approved: {len(approved)}")
    return result["papers"]

async def test_parser(papers):
    print("\n[TEST] Parser Agent")
    # Take only 1 approved paper for speed
    approved = [p for p in papers if p["status"] == "approved"][:1]
    if not approved:
        print("Skipping parser (no approved papers)")
        return papers
        
    state = {"papers": approved}
    result = await parser_node(state)
    print("Parsed papers:", len([p for p in result["papers"] if p.get("content")]))
    return result["papers"]

async def test_writer(papers):
    print("\n[TEST] Writer Agent")
    # Ensure they have content (mock if needed)
    for p in papers:
        if p["status"] == "approved" and not p.get("content"):
             p["content"] = "Mock content for writing test."
             
    state = {"papers": papers, "query": "Quantum Computing for Finance"}
    result = await writer_node(state)
    print("Sections drafted:", list(result["draft_sections"].keys()))

async def main():
    print("=== STARTING AGENT UNIT TESTS ===")
    
    # 1. Supervisor
    sup_result = await test_supervisor()
    
    # 2. Search
    papers = await test_search(sup_result["sub_questions"])
    
    # 3. Screener
    screened_papers = await test_screener(papers)
    
    # 4. Parser
    parsed_papers = await test_parser(screened_papers)
    
    # 5. Writer
    await test_writer(parsed_papers)
    
    print("\n=== ALL TESTS COMPLETED ===")

if __name__ == "__main__":
    asyncio.run(main())
