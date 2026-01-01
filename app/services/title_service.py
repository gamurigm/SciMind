"""
Title Service - Generates enhanced, unique titles for LaTeX documents using AI.
Each new document gets a unique title based on research questions and topic.
"""
import os
from typing import List, Optional
from nim_client import get_async_client, MODELS
import json
import re

TITLE_GENERATION_PROMPT = """You are an expert in academic writing and systematic literature reviews.

Your task is to generate a unique, professional, and descriptive title for a systematic literature review paper.

## Requirements:
1. The title should be specific to the research questions and topic
2. It should be concise (ideally 8-15 words, maximum 20 words)
3. It should follow academic conventions (e.g., "A Systematic Literature Review on...")
4. It should be unique and not generic
5. The title must be in English
6. Avoid redundant phrases like "A Review of a Review"

## Input:
- Research Topic: {research_topic}
- Research Questions: {research_questions}
- Previous Titles (to avoid duplication): {previous_titles}

## Output:
Generate ONLY a JSON object with this structure:
{{
  "title": "The generated title here",
  "subtitle": "Optional subtitle if needed (can be empty string)",
  "reasoning": "Brief explanation of why this title is appropriate"
}}

Do not include any text outside the JSON block. Return only valid JSON."""


async def generate_enhanced_title(
    research_topic: str,
    research_questions: List[str],
    previous_titles: Optional[List[str]] = None,
    session_id: Optional[str] = None
) -> dict:
    """
    Generates an enhanced, unique title for a LaTeX document using AI.
    
    Args:
        research_topic: The main research topic
        research_questions: List of research questions
        previous_titles: List of previously generated titles to avoid duplication
        session_id: Optional session ID for caching
        
    Returns:
        dict with keys: 'title', 'subtitle', 'reasoning'
    """
    if previous_titles is None:
        previous_titles = []
    
    # Format research questions for the prompt
    questions_text = "\n".join([f"- {q}" for q in research_questions]) if research_questions else "None provided"
    previous_titles_text = "\n".join([f"- {t}" for t in previous_titles]) if previous_titles else "None (first document)"
    
    prompt = TITLE_GENERATION_PROMPT.format(
        research_topic=research_topic or "Systematic Literature Review",
        research_questions=questions_text,
        previous_titles=previous_titles_text
    )
    
    try:
        client = get_async_client("writing")
        response = await client.chat.completions.create(
            model=MODELS["writing"],
            messages=[
                {"role": "system", "content": "You are an expert academic writer specializing in systematic literature reviews."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,  # Some creativity but still focused
            max_tokens=500,
        )
        
        content = response.choices[0].message.content
        if not content:
            raise ValueError("Empty response from AI model")
        
        # Extract JSON from response
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0]
        elif "```" in content:
            content = content.split("```")[1].split("```")[0]
        
        content = content.strip()
        
        # Find JSON object
        start_idx = content.find("{")
        end_idx = content.rfind("}") + 1
        if start_idx != -1 and end_idx > start_idx:
            content = content[start_idx:end_idx]
        
        result = json.loads(content)
        
        # Validate and clean title
        title = result.get("title", "").strip()
        if not title:
            # Fallback title
            title = f"A Systematic Literature Review on {research_topic}"
        
        # Ensure title is not too long (LaTeX can handle it, but it's better to keep it reasonable)
        if len(title) > 150:
            title = title[:147] + "..."
        
        return {
            "title": title,
            "subtitle": result.get("subtitle", "").strip(),
            "reasoning": result.get("reasoning", "").strip()
        }
        
    except json.JSONDecodeError as e:
        print(f"[TitleService] JSON decode error: {e}")
        print(f"[TitleService] Raw content: {content[:200]}...")
        # Fallback to a generated title
        return {
            "title": f"A Systematic Literature Review on {research_topic}",
            "subtitle": "",
            "reasoning": "Fallback title due to parsing error"
        }
    except Exception as e:
        print(f"[TitleService] Error generating title: {e}")
        # Fallback title
        return {
            "title": f"A Systematic Literature Review on {research_topic}",
            "subtitle": "",
            "reasoning": f"Fallback title due to error: {str(e)}"
        }


def get_previous_titles_from_session(session_data: dict) -> List[str]:
    """
    Extracts previous document titles from a session.
    
    Args:
        session_data: Session dictionary containing documents
        
    Returns:
        List of previous titles
    """
    titles = []
    documents = session_data.get("documents", [])
    for doc in documents:
        if isinstance(doc, dict):
            doc_title = doc.get("title", "")
        elif hasattr(doc, "title"):
            doc_title = doc.title
        else:
            continue
        
        if doc_title:
            # Extract just the title part (remove prefixes like "SLR Report (PDF) - ")
            clean_title = re.sub(r"^SLR Report \(.*?\) - ", "", doc_title)
            if clean_title and clean_title not in titles:
                titles.append(clean_title)
    
    return titles


