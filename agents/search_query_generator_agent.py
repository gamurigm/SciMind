"""
Search Query Generator Agent - Uses NVIDIA NIM via OpenAI-compatible API
Generates search queries optimized for multiple academic databases.
"""
from openai import AsyncOpenAI
from pydantic import BaseModel, Field
from typing import List, Dict, Optional
import os
import json
from pathlib import Path
from utils.cache_manager import get_cached, save_to_cache

# Load .env from the SciMind directory
env_path = Path(__file__).parent.parent / ".env"
from dotenv import load_dotenv
load_dotenv(env_path)

print(f"[DEBUG] Search Agent - Loaded .env from: {env_path}")

# =============================================================================
# Output Models
# =============================================================================

class SourceQuery(BaseModel):
    """A search query optimized for a specific source."""
    source: str = Field(..., description="Source name: scopus, google_scholar, semantic_scholar, arxiv, ieee")
    query_string: str = Field(..., description="The query string in the source's syntax")
    explanation: str = Field("", description="Brief explanation of the query structure")


class SearchTerms(BaseModel):
    """Extracted and expanded search terms."""
    primary_terms: List[str] = Field(default_factory=list, description="Main search terms")
    synonyms: Dict[str, List[str]] = Field(
        default_factory=dict, 
        description="Dictionary mapping terms to their synonyms"
    )
    related_terms: List[str] = Field(default_factory=list, description="Related concepts")
    excluded_terms: List[str] = Field(default_factory=list, description="Terms to exclude")


class MultiSourceQueryResult(BaseModel):
    """Complete result with queries for all sources."""
    terms: SearchTerms
    queries: List[SourceQuery]
    base_boolean_query: str = Field("", description="Base boolean query that can be adapted")


# =============================================================================
# NVIDIA NIM Client
# =============================================================================

# Load config from environment
NVIDIA_BASE_URL = os.getenv("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1")
NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY", "")
# Default to screening model for search queries (faster)
MODEL_NAME = os.getenv("MODEL_SCREENING", "nvidia/nemotron-3-nano-30b-a3b")

# Create async client
from nim_client import get_async_client
async_client = get_async_client("screening")


SYSTEM_PROMPT = """You are an expert in academic searches and scientific databases.

Your task is to generate search queries optimized for multiple academic sources.

## SYNTAX BY SOURCE:

### SCOPUS
- Use TITLE-ABS-KEY("term") to search in title, abstract, and keywords
- Operators: AND, OR, AND NOT
- Wildcards: * for truncation, ? for one character
- Example: TITLE-ABS-KEY("machine learning" AND "cybersecurity")

### GOOGLE SCHOLAR
- Exact phrases in quotes: "machine learning"
- OR for alternatives: (AI OR "artificial intelligence")
- Exclude with -: -review -survey
- NO complex boolean operators or nesting > 2 levels
- Example: "machine learning" cybersecurity -review

### SEMANTIC SCHOLAR
- Simple syntax
- Phrases in quotes
- Example: "machine learning" cybersecurity
- **NO DATES**: Do not include years in the query string.

### ARXÍV
- Usa ti: (título), abs: (resumen)
- Operadores: AND, OR
- Mantenlo simple, evita anidamiento excesivo.
- **NO DATES**: Do not include years in the query string.
- Ejemplo: (ti:"machine learning" OR abs:"machine learning") AND (ti:security OR abs:security)

### COMMON RULES
1. **NO DATES**: DO NOT include years, dates, or year prefixes (e.g., "2023", "2020-2025", "y:2024", "year:2022") in the `query_string`. This is CRITICAL. The date filtered is handled by the backend.
2. **ENGLISH TERMS**: The queries must use English terms.
3. **SPANISH EXPLANATIONS**: The `explanation` field must be in Spanish.

### STRATEGY
1. **DEEP SEMANTIC UNDERSTANDING**: Before generating queries, identify 2-3 CORE CONCEPTS of the user's request (e.g., "Machine Learning" AND "Cybersecurity").
2. **BOOLEAN LOGIC CONSTRUCTION**: Build the query by intersecting these concepts.
   - Structure: `(Concept1 OR Synonym1 OR Synonym2) AND (Concept2 OR Synonym3)`
   - **MANDATORY**: Use parentheses to group synonyms.
   - **MANDATORY**: Join concept groups with `AND`.
3. **HIGH-IMPACT KEYWORDS**: Use specific, technical, and domain-relevant keywords.
4. **SYNONYM EXPANSION**: Include relevant acronyms and alternative spellings.

CRITICAL INSTRUCTION: Although these instructions are in English, your FINAL EXPLANATIONS AND TERM LISTS MUST BE IN SPANISH. 
However, the queries themselves must use ENGLISH TERMS as most scientific literature is in English.

IMPORTANT: Respond ONLY with a valid JSON with this exact structure (use 'query_string', not 'query'):
{
  "terms": {
    "primary_terms": ["term1", "term2"],
    "synonyms": {"term1": ["syn1", "syn2"]},
    "related_terms": ["related1"],
    "excluded_terms": ["exclude1"]
  },
  "queries": [
    {
      "source": "scopus", 
      "query_string": "generated_query_in_english", 
      "explanation": "explicación_en_español_detallada"
    }
  ],
  "base_boolean_query": "boolean_query_in_english"
}

CRITICAL: The 'explanation' field must be in Spanish. All search terms and queries must be in English.
STRICTLY NO DATES OR YEARS IN THE query_string.
Do not include any text outside the JSON block.
"""


async def generate_search_queries(
    research_topic: str,
    research_questions: List[str],
    active_sources: List[str] = None,
    date_range: tuple = (2015, 2025)
) -> MultiSourceQueryResult:
    """
    Generate search queries for multiple academic sources.
    
    Args:
        research_topic: Main research topic
        research_questions: List of research questions
        active_sources: List of sources to generate queries for
        date_range: Tuple of (start_year, end_year)
        
    Returns:
        MultiSourceQueryResult with queries for each source
    """
    # Check Cache
    cache_input = {
        "topic": research_topic, 
        "questions": research_questions, 
        "sources": active_sources,
        "date_range": date_range
    }
    cached_data = get_cached("search_queries", cache_input)
    if cached_data:
        print("[CACHE] Using cached search queries.")
        return MultiSourceQueryResult(**cached_data)

    if active_sources is None:
        active_sources = ["scopus", "google_scholar", "semantic_scholar", "arxiv"]
    
    user_prompt = f"""Research Topic: "{research_topic}"

Research Questions:
{chr(10).join(f'- {q}' for q in research_questions)}

Target Sources: {', '.join(active_sources)}

Please generate optimized search queries for these sources.
REMEMBER: Queries in English, Explanations in Spanish."""
    
    try:
        print(f"[DEBUG] Generating queries using model: {MODEL_NAME}")
        response = await async_client.chat.completions.create(
            model=MODEL_NAME, 
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.2, # Lower temperature for better JSON adherence
            max_tokens=4096,
        )
        
        content = response.choices[0].message.content
        print(f"[DEBUG] Raw content received (len={len(content) if content else 0}): {str(content)[:100]}...")
        
        if not content:
            raise ValueError("Empty response content from AI model")
        
        # Try to extract JSON from the response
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
        
        try:
            data = json.loads(content)
        except json.JSONDecodeError as je:
            print(f"[ERROR] JSON Decode Error: {je}")
            print(f"[DEBUG] Failed content: {content}")
            raise

            
        result = MultiSourceQueryResult(**data)
        
        # Save to Cache
        save_to_cache("search_queries", cache_input, result)
        
        return result
        
    except Exception as e:
        print(f"Query generation error: {e}")
        # Return fallback
        return MultiSourceQueryResult(
            terms=SearchTerms(primary_terms=research_topic.split()),
            queries=[
                SourceQuery(
                    source=s, 
                    query_string=research_topic, 
                    explanation=f"Error al generar query: {str(e)}"
                ) for s in active_sources
            ],
            base_boolean_query=research_topic
        )


def generate_search_queries_sync(
    research_topic: str,
    research_questions: List[str],
    active_sources: List[str] = None,
    date_range: tuple = (2015, 2025)
) -> MultiSourceQueryResult:
    """Synchronous version for testing."""
    import asyncio
    return asyncio.run(generate_search_queries(
        research_topic, 
        research_questions, 
        active_sources, 
        date_range
    ))


# =============================================================================
# Query Syntax Converters
# =============================================================================

def convert_to_scopus(base_query: str, terms: SearchTerms) -> str:
    """Convert a base query to Scopus syntax."""
    # Build TITLE-ABS-KEY query
    term_parts = []
    
    # Use generic generic conversion if terms are empty (fallback)
    if not terms.primary_terms:
         return f'TITLE-ABS-KEY("{base_query}")'

    for term in terms.primary_terms:
        # Include synonyms with OR
        synonyms = terms.synonyms.get(term, [])
        if synonyms:
            all_terms = [term] + synonyms
            quoted_terms = [f'"{t}"' for t in all_terms]
            term_parts.append(f'TITLE-ABS-KEY({" OR ".join(quoted_terms)})')
        else:
            term_parts.append(f'TITLE-ABS-KEY("{term}")')
    
    return " AND ".join(term_parts)


def convert_to_google_scholar(base_query: str, terms: SearchTerms) -> str:
    """Convert a base query to Google Scholar syntax."""
    if not terms.primary_terms:
         return f'"{base_query}"'

    parts = []
    for term in terms.primary_terms:
        synonyms = terms.synonyms.get(term, [])
        if synonyms:
            all_terms = [term] + synonyms
            quoted_terms = [f'"{t}"' for t in all_terms]
            parts.append(f'({" OR ".join(quoted_terms)})')
        else:
            parts.append(f'"{term}"')
    
    # Add exclusions
    exclusions = " ".join(f"-{e}" for e in terms.excluded_terms)
    
    query = " ".join(parts)
    if exclusions:
        query += f" {exclusions}"
    
    return query


def convert_to_arxiv(base_query: str, terms: SearchTerms) -> str:
    """Convert a base query to ArXiv syntax."""
    if not terms.primary_terms:
        return f'all:"{base_query}"'

    parts = []
    for term in terms.primary_terms:
        # Search in title OR abstract for each term
        parts.append(f'(ti:"{term}" OR abs:"{term}")')
    
    return " AND ".join(parts)
