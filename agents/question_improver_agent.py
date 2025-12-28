"""
Question Improver Agent - Uses NVIDIA NIM via OpenAI-compatible API
Suggests improvements to research questions using PICOC methodology.
"""
from openai import AsyncOpenAI
from pydantic import BaseModel, Field
from typing import List, Optional
import os
import json
from pathlib import Path

# Load .env from the SciMind directory
env_path = Path(__file__).parent.parent / ".env"
from dotenv import load_dotenv
load_dotenv(env_path)

print(f"[DEBUG] Loaded .env from: {env_path}")
print(f"[DEBUG] NVIDIA_API_KEY exists: {bool(os.getenv('NVIDIA_API_KEY'))}")

# =============================================================================
# Output Models
# =============================================================================

class ImprovedQuestion(BaseModel):
    """An improved research question with explanation."""
    original: str = Field(..., description="Original question")
    improved: str = Field(..., description="Improved version of the question")
    reasoning: str = Field(..., description="Why this improvement was made")
    keywords_extracted: List[str] = Field(default_factory=list, description="Key terms extracted")
    
    # PICOC breakdown
    population: Optional[str] = Field(None, description="Population/problem identified")
    intervention: Optional[str] = Field(None, description="Intervention/approach identified")
    comparison: Optional[str] = Field(None, description="Comparison identified")
    outcome: Optional[str] = Field(None, description="Outcome identified")
    context: Optional[str] = Field(None, description="Context identified")


class QuestionImprovementResult(BaseModel):
    """Complete result from question improvement."""
    improved_questions: List[ImprovedQuestion]
    general_suggestions: str = Field("", description="General suggestions for the research")
    suggested_secondary_questions: List[str] = Field(
        default_factory=list, 
        description="Additional questions suggested by AI"
    )


# =============================================================================
# NVIDIA NIM Client
# =============================================================================

NVIDIA_BASE_URL = os.getenv("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1")
NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY", "")

# Create async client
async_client = AsyncOpenAI(
    base_url=NVIDIA_BASE_URL,
    api_key=NVIDIA_API_KEY,
)

SYSTEM_PROMPT = """You are an expert in scientific research methodology and Systematic Literature Reviews (SLR).

Your task is to improve research questions following the PICOC methodology:
- Population: Who or what is being studied?
- Intervention: What is being proposed or evaluated?
- Comparison: What is it compared to? (optional)
- Outcome: What results are sought?
- Context: In what environment or context?

CRITICAL INSTRUCTION: Although these instructions are in English, your FINAL OUTPUT MUST BE IN SPANISH. 
All improved questions, reasoning, and suggestions must be written in professional academic Spanish.

IMPORTANT: Respond ONLY with a valid JSON with this exact structure:
{
  "improved_questions": [
    {
      "original": "original question",
      "improved": "versión mejorada en ESPAÑOL",
      "reasoning": "razonamiento en ESPAÑOL",
      "keywords_extracted": ["keyword1", "keyword2"],
      "population": "población en ESPAÑOL",
      "intervention": "intervención en ESPAÑOL",
      "comparison": null,
      "outcome": "resultado en ESPAÑOL",
      "context": "contexto en ESPAÑOL"
    }
  ],
  "general_suggestions": "sugerencias generales en ESPAÑOL",
  "suggested_secondary_questions": ["pregunta secundaria 1 en ESPAÑOL", "pregunta secundaria 2 en ESPAÑOL"]
}
"""


async def improve_questions(
    questions: List[str],
    research_topic: str
) -> QuestionImprovementResult:
    """
    Improve a list of research questions using AI.
    
    Args:
        questions: List of research question strings
        research_topic: The main research topic for context
        
    Returns:
        QuestionImprovementResult with improved questions
    """
    user_prompt = f"""Tema de Investigacion: "{research_topic}"

Preguntas de investigacion actuales:
{chr(10).join(f'{i+1}. {q}' for i, q in enumerate(questions))}

Mejora cada pregunta siguiendo PICOC y extrae palabras clave.
Responde SOLO con JSON valido."""

    try:
        response = await async_client.chat.completions.create(
            model="nvidia/nemotron-3-nano-30b-a3b",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.7,
            max_tokens=4096,
        )
        
        content = response.choices[0].message.content
        
        # Try to extract JSON from the response
        # Handle case where model might include thinking or markdown
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0]
        elif "```" in content:
            content = content.split("```")[1].split("```")[0]
        
        # Clean the content
        content = content.strip()
        
        # Find JSON object
        start_idx = content.find("{")
        end_idx = content.rfind("}") + 1
        if start_idx != -1 and end_idx > start_idx:
            content = content[start_idx:end_idx]
        
        # Parse JSON
        data = json.loads(content)
        
        # Ensure required fields exist
        if "improved_questions" not in data:
            # Try to construct from what we have
            data = {
                "improved_questions": [
                    {
                        "original": q,
                        "improved": q,
                        "reasoning": "No se pudo procesar",
                        "keywords_extracted": []
                    }
                    for q in questions
                ],
                "general_suggestions": "",
                "suggested_secondary_questions": []
            }
        
        return QuestionImprovementResult(**data)
        
    except json.JSONDecodeError as e:
        print(f"JSON parse error: {e}")
        print(f"Content was: {content[:500] if 'content' in dir() else 'N/A'}")
        # Return original questions on error
        return QuestionImprovementResult(
            improved_questions=[
                ImprovedQuestion(
                    original=q,
                    improved=q,
                    reasoning="Error al procesar con IA",
                    keywords_extracted=[]
                )
                for q in questions
            ],
            general_suggestions="",
            suggested_secondary_questions=[]
        )
    except Exception as e:
        print(f"AI improvement error: {e}")
        raise


# Synchronous version for testing
def improve_questions_sync(
    questions: List[str],
    research_topic: str
) -> QuestionImprovementResult:
    """Synchronous version for testing."""
    import asyncio
    return asyncio.run(improve_questions(questions, research_topic))
