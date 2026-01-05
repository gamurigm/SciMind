from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from app.utils.pydantic_ai_shim import Agent, OpenAIModel, OpenAIProvider
from nim_client import KEY_NEMOTRON, BASE_URL, MODELS
import asyncio
import time
from datetime import datetime, timezone

from app.utils.workflow_timing import merge_timings

try:
    import logfire
except Exception:  # pragma: no cover
    logfire = None

# --- Result Schemas ---
class ScreeningResult(BaseModel):
    relevant: bool = Field(..., description="Whether the paper is relevant to the topic")
    score: float = Field(..., description="Relevance score from 0.0 to 1.0")
    reason: str = Field(..., description="Brief explanation for the decision")

class QualityResult(BaseModel):
    scores: Dict[str, int] = Field(..., description="Scores for Q1-Q5")
    total: int = Field(..., description="Sum of all scores")
    normalized: float = Field(..., description="Score normalized to 0.0-1.0")


def _coerce_quality(scores: Dict[str, Any]) -> tuple[Dict[str, int], int, float]:
    """Normalize quality scoring deterministically.

    The LLM might output inconsistent totals/normalized values. We enforce:
    - Q1..Q5 each in {0,1}
    - total = sum(Q1..Q5)
    - normalized = total / 5
    """
    keys = ["Q1", "Q2", "Q3", "Q4", "Q5"]
    clean: Dict[str, int] = {}
    for k in keys:
        raw = scores.get(k, 0) if isinstance(scores, dict) else 0
        try:
            v = int(raw)
        except Exception:
            v = 0
        # clamp to {0,1}
        v = 1 if v >= 1 else 0
        clean[k] = v
    total = int(sum(clean.values()))
    normalized = round(total / 5.0, 6)
    return clean, total, normalized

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
    system_prompt="You are a strict PRISMA screener. Analyze the abstract critically. REJECT the paper if it does not directly address the specific research topic or if it is a duplicate/survey when original research is required. Prioritize precision over recall."
)

quality_agent = Agent(
    model,
    output_type=QualityResult,
    system_prompt="Analyze the methodological quality of qualitative research based on its abstract."
)

async def screener_node(state: dict) -> dict:
    print("--- Screener (PydanticAI): Filtering & Quality Assessment ---")

    phase = "screener"
    started_at = datetime.now(timezone.utc).isoformat()
    t0 = time.perf_counter()
    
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
                scr_prompt = (
                    f"Research Topic: {query}\n"
                    f"Paper Title: {paper['title']}\n"
                    f"Abstract: {paper['abstract']}\n\n"
                    "Task: Evaluate strict relevance for a Systematic Literature Review.\n"
                    "Criteria:\n"
                    "1. Does this paper DIRECTLY refer to the Research Topic?\n"
                    "2. Is it a scientific/academic contribution?\n"
                    "3. REJECT if: Off-topic, too broad, merely mentions keywords without substance, or is a tutorial/poster.\n"
                    "Decision (Relevant/Not Relevant):"
                )
                scr_result = await screening_agent.run(scr_prompt)
                data = scr_result.output
                
                paper["status"] = "approved" if data.relevant else "rejected"
                paper["relevance_score"] = data.score
                paper["relevance_reason"] = data.reason
                
                # 2. Quality Check (only if approved)
                if data.relevant:
                    # Qualitative appraisal (CASP/JBI-inspired) based on abstract
                    q_prompt = (
                        f"Assess qualitative research quality for: {paper['title']}\n"
                        f"Abstract: {paper['abstract']}\n"
                        "Return Q1-Q5 as 0/1 only.\n"
                        "Criteria:\n"
                        "Q1: Aim/research question is clearly stated?\n"
                        "Q2: Qualitative methodology/design is appropriate and described?\n"
                        "Q3: Data collection and sampling/context are described adequately?\n"
                        "Q4: Data analysis approach is described and appears rigorous (e.g., coding/triangulation)?\n"
                        "Q5: Findings/interpretation are supported by data and credibility/trustworthiness is considered?"
                    )
                    q_result = await quality_agent.run(q_prompt)
                    q_data = q_result.output

                    scores, total, normalized = _coerce_quality(q_data.scores)
                    paper["quality"] = {
                        "paper_id": paper["id"],
                        "scores": scores,
                        "total_score": float(total),
                        "normalized_score": normalized,
                        "passes_threshold": normalized >= 0.5,
                        "criteria": {
                            "Q1": "Pregunta/objetivo claro",
                            "Q2": "Diseño cualitativo apropiado y descrito",
                            "Q3": "Recolección de datos y muestreo/contexto descritos",
                            "Q4": "Análisis descrito y riguroso (p.ej., codificación/triangulación)",
                            "Q5": "Hallazgos respaldados y credibilidad/validez cualitativa considerada",
                        },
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
    if logfire:
        with logfire.span("workflow.phase", phase=phase):
            screened_papers = await asyncio.gather(*tasks)
    else:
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

    ended_at = datetime.now(timezone.utc).isoformat()
    dt = round(time.perf_counter() - t0, 6)
    timings_existing = (state.get("timings") or {}) if isinstance(state, dict) else (getattr(state, "timings", {}) or {})
    timings = merge_timings(
        timings_existing,
        {
            "phases": {
                phase: {
                    "started_at": started_at,
                    "ended_at": ended_at,
                    "seconds": dt,
                    "papers_total": len(papers_list),
                    "papers_approved": approved_count,
                    "papers_rejected": rejected_count,
                }
            }
        },
    )

    return {
        "papers": screened_papers,
        "prisma": current_prisma,
        "current_step": "parse",
        "timings": timings
    }
