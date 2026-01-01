from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from app.utils.pydantic_ai_shim import Agent, OpenAIModel, OpenAIProvider
from nim_client import KEY_NEMOTRON, BASE_URL, MODELS
import asyncio

# --- Result Schemas ---
class ScreeningResult(BaseModel):
    relevant: bool = Field(..., description="Whether the paper is relevant to the topic")
    score: float = Field(..., description="Relevance score from 0.0 to 1.0")
    reason: str = Field(..., description="Brief explanation for the decision")

class QualityResult(BaseModel):
    scores: Dict[str, int] = Field(..., description="Scores for Q1-Q5")
    total: int = Field(..., description="Sum of all scores")
    normalized: float = Field(..., description="Score normalized to 0.0-1.0")

# Initialize the (shim) OpenAI provider/model for NVIDIA NIM
provider = OpenAIProvider(
    base_url=BASE_URL,
    api_key=KEY_NEMOTRON
)

model = OpenAIModel(
    MODELS["screening"],
    provider=provider
)

screening_agent = Agent(
    model,
    output_type=ScreeningResult,
    system_prompt="You are an expert researcher. Be PERMISSIVE: if a paper has any connection to the topic, mark it relevant."
)

quality_agent = Agent(
    model,
    output_type=QualityResult,
    system_prompt="Analyze the scientific quality of research based on its abstract."
)

async def screener_node(state: dict) -> dict:
    print("--- Screener (PydanticAI): Filtering & Quality Assessment ---")
    
    # Use a semaphore to limit concurrent LLM calls and avoid 429 errors
    sem = asyncio.Semaphore(3)
    
    if isinstance(state, dict):
        papers = state.get("papers", [])
        query = state.get("query", "")
    else:
        papers = state.papers
        query = state.query
    
    # Ensure papers are dicts for mutation
    papers_list = [p.model_dump() if not isinstance(p, dict) else p for p in papers]
    
    async def process_one(paper: Dict[str, Any]) -> Dict[str, Any]:
        if paper.get("status") != "pending":
            return paper
            
        async with sem:
            # 1. Relevancy Check
            try:
                scr_prompt = f"Topic: {query}\nPaper: {paper['title']}\nAbstract: {paper['abstract']}"
                scr_result = await screening_agent.run(scr_prompt)
                data = scr_result.output
                
                paper["status"] = "approved" if data.relevant else "rejected"
                paper["relevance_score"] = data.score
                paper["relevance_reason"] = data.reason
                
                # 2. Quality Check (only if approved)
                if data.relevant:
                    q_prompt = f"Assess quality for: {paper['title']}\nAbstract: {paper['abstract']}\nCriteria:\nQ1: Objective clear?\nQ2: Methodology described?\nQ3: Results clear?\nQ4: Limitations discussed?\nQ5: Conclusion supported?"
                    q_result = await quality_agent.run(q_prompt)
                    q_data = q_result.output
                    
                    paper["quality"] = {
                        "paper_id": paper["id"],
                        "scores": q_data.scores,
                        "total_score": float(q_data.total),
                        "normalized_score": q_data.normalized,
                        "passes_threshold": q_data.normalized >= 0.5
                    }
            except Exception as e:
                print(f"PydanticAI error for {paper.get('title')}: {e}")
                # Fallback for errors: approve to keep workflow moving
                paper["status"] = "approved"
                paper["relevance_score"] = 0.5
                paper["relevance_reason"] = f"Automatic approval due to error: {str(e)}"
            
        return paper

    # Process concurrently
    tasks = [process_one(p) for p in papers_list]
    screened_papers = await asyncio.gather(*tasks)
    
    approved_count = len([p for p in screened_papers if p["status"] == "approved"])
    rejected_count = len(screened_papers) - approved_count
    print(f"Screening complete. Approved: {approved_count}/{len(papers_list)}")
    
    # Update PRISMA state
    if isinstance(state, dict):
        current_prisma = state.get("prisma", {})
    else:
        current_prisma = state.prisma.model_dump() if hasattr(state.prisma, "model_dump") else state.prisma

    if isinstance(current_prisma, dict):
        current_prisma["excluded_screening"] = {"name": "Excluded (Screening)", "count": rejected_count}
        current_prisma["eligibility"] = {"name": "Eligibility", "count": approved_count}
        current_prisma["excluded_eligibility"] = {"name": "Excluded (Eligibility)", "count": 0} # Often 0 if no full-text rejection yet
        current_prisma["included"] = {"name": "Included", "count": approved_count}

    return {
        "papers": screened_papers,
        "prisma": current_prisma,
        "current_step": "parse"
    }
