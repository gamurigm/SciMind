"""
Supervisor Agent - Research Planning with Human-in-the-Loop support
Generates a human-readable research plan for user review and approval.
"""
from ..schemas import ResearchState
from ..nim_client import get_base_client, MODELS
import json

def supervisor_node(state: dict):
    """
    The Thinking Agent that plans the research.
    Uses Qwen3-Next-80B-Thinking.
    
    Enhanced for HitL:
    - Generates a Markdown-formatted plan for user review
    - Can incorporate user_feedback to refine the plan
    - Sets plan_approved=False to trigger HitL checkpoint
    """
    query = state.get("query")
    user_feedback = state.get("user_feedback")
    
    # If this is a refinement cycle (user provided feedback)
    if user_feedback:
        print(f"--- Supervisor: Refining plan based on feedback ---")
        existing_questions = state.get("sub_questions", [])
        return _refine_plan(query, existing_questions, user_feedback)
    
    print(f"--- Supervisor: Planning for '{query}' ---")
    
    client = get_base_client()
    model = MODELS["thinking"]
    
    prompt = f"""You are the Research Supervisor for a Systematic Literature Review (SLR).

Topic: "{query}"

Your task is to create a research plan. Break down the topic into 3-5 specific, search-friendly research questions.

Return a JSON object with this exact structure:
{{
    "sub_questions": ["question 1", "question 2", ...],
    "reasoning": "Brief explanation of why these questions cover the topic comprehensively"
}}

Make the questions specific enough to find relevant papers on arXiv, but broad enough to capture key aspects of the topic.
"""
    
    try:
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.6,
            max_tokens=1024
        )
        
        content = response.choices[0].message.content
        # Clean markdown wrappers
        clean_content = content.replace("```json", "").replace("```", "").strip()
        data = json.loads(clean_content)
        
        sub_questions = data.get("sub_questions", [])
        reasoning = data.get("reasoning", "")
        
        # Generate human-readable Markdown plan
        plan_md = _generate_plan_markdown(query, sub_questions, reasoning)
        
        return {
            "sub_questions": sub_questions,
            "plan_markdown": plan_md,
            "plan_approved": False,  # Requires user approval
            "reasoning_traces": [f"Plan created: {reasoning}"],
            "current_step": "awaiting_approval"
        }
        
    except Exception as e:
        print(f"Supervisor Error: {e}")
        return {
            "reasoning_traces": [f"Supervisor Error: {str(e)}"],
            "plan_markdown": f"## Error\n\nFailed to generate plan: {str(e)}",
            "plan_approved": False
        }


def _generate_plan_markdown(query: str, sub_questions: list, reasoning: str) -> str:
    """
    Generates a Markdown-formatted research plan for user review.
    """
    questions_md = "\n".join([f"- [ ] **Q{i+1}:** {q}" for i, q in enumerate(sub_questions)])
    
    plan = f"""# 📋 Research Plan

## Topic
**{query}**

## Research Questions
The following questions will guide the literature search:

{questions_md}

## Rationale
{reasoning}

---

### Instructions
- Review the questions above
- To **approve**: Set `plan_approved: true`
- To **modify**: Provide feedback in `user_feedback` field

*Example feedback: "Add a question about ethical considerations" or "Remove Q2, too specific"*
"""
    return plan


def _refine_plan(query: str, existing_questions: list, feedback: str) -> dict:
    """
    Refines the research plan based on user feedback.
    """
    client = get_base_client()
    model = MODELS["thinking"]
    
    questions_str = "\n".join([f"- Q{i+1}: {q}" for i, q in enumerate(existing_questions)])
    
    prompt = f"""You are refining a research plan based on user feedback.

Original Topic: "{query}"

Current Research Questions:
{questions_str}

User Feedback: "{feedback}"

Task: Modify the research questions according to the user's feedback.
Return a JSON object:
{{
    "sub_questions": ["updated question 1", "updated question 2", ...],
    "reasoning": "Explanation of changes made based on feedback"
}}
"""
    
    try:
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.5,
            max_tokens=1024
        )
        
        content = response.choices[0].message.content
        clean_content = content.replace("```json", "").replace("```", "").strip()
        data = json.loads(clean_content)
        
        sub_questions = data.get("sub_questions", existing_questions)
        reasoning = data.get("reasoning", "Plan refined based on feedback")
        
        plan_md = _generate_plan_markdown(query, sub_questions, reasoning)
        
        return {
            "sub_questions": sub_questions,
            "plan_markdown": plan_md,
            "plan_approved": False,  # Still needs approval after refinement
            "user_feedback": None,  # Clear the feedback
            "reasoning_traces": [f"Plan refined: {reasoning}"],
            "current_step": "awaiting_approval"
        }
        
    except Exception as e:
        print(f"Refinement Error: {e}")
        return {
            "reasoning_traces": [f"Refinement Error: {str(e)}"],
            "plan_approved": False
        }
