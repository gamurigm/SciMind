from typing import List, Optional
from pydantic import BaseModel, Field
from app.utils.pydantic_ai_shim import Agent, OpenAIModel, OpenAIProvider
from nim_client import KEY_NEMOTRON, BASE_URL, MODELS
from app.schemas import ResearchState
import asyncio

class SupervisorPlan(BaseModel):
    plan_markdown: str = Field(..., description="The research plan in markdown format")
    sub_questions: List[str] = Field(..., description="List of specific research questions")
    reasoning: str = Field(..., description="Reasoning behind the plan")

# Initialize the (shim) OpenAI provider/model for NVIDIA NIM
provider = OpenAIProvider(
    base_url=BASE_URL,
    api_key=KEY_NEMOTRON
)

model = OpenAIModel(
    MODELS["screening"],
    provider=provider
)

# Create the PydanticAI Agent
supervisor_agent_instance = Agent(
    model,
    output_type=SupervisorPlan,
    system_prompt="You are an expert Research Supervisor creating a Systematic Literature Review (SLR) plan."
)

async def supervisor_node(state: ResearchState) -> dict:
    """
    Research Supervisor Agent using PydanticAI.
    Generates a research plan based on the user's query.
    """
    # Extract data from state
    if isinstance(state, dict):
        current_query = state.get("query", "")
        feedback = state.get("user_feedback")
    else:
        current_query = state.query
        feedback = state.user_feedback

    print(f"--- Supervisor (PydanticAI): Planning for '{current_query}' ---")
    
    if feedback:
        prompt = f"""
        The user provided feedback on the current research plan for: "{current_query}".
        Feedback: {feedback}
        Please refine the plan and sub-questions accordingly.
        """
    else:
        prompt = f"""
        Research Topic: "{current_query}"
        1. Generate 3-5 specific, search-friendly research questions.
        2. Write a rationale/plan in Markdown.
        """

    try:
        # Run the agent
        result = await supervisor_agent_instance.run(prompt)
        plan = result.output

        return {
            "sub_questions": plan.sub_questions,
            "plan_markdown": plan.plan_markdown,
            "plan_approved": False,
            "reasoning_traces": [f"Plan created using PydanticAI: {plan.reasoning}"],
            "current_step": "awaiting_approval"
        }

    except Exception as e:
        print(f"Supervisor Error (PydanticAI): {e}")
        # Fallback plan if Agent fails
        return {
            "sub_questions": [f"What are the key aspects of {current_query}?"],
            "plan_markdown": f"# Plan for {current_query}\n\n(Generated via fallback due to PydanticAI error: {str(e)})",
            "plan_approved": False,
            "current_step": "awaiting_approval"
        }
