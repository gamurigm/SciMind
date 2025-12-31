"""
Graph Agent - Graphiti Integration for SciMind
Handles knowledge graph construction and semantic querying using Graphiti.
Configured to use NVIDIA NIM models instead of OpenAI.
"""
import os
import uuid
from typing import Dict, Any, List
from dotenv import load_dotenv

load_dotenv()

# Neo4j Configuration
# For local dev with Docker: docker run -d --name neo4j -p 7474:7474 -p 7687:7687 -e NEO4J_AUTH=neo4j/password neo4j:latest
NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD")

# Validate Neo4j password
if not NEO4J_PASSWORD:
    print("[WARNING] NEO4J_PASSWORD not set in environment variables. Please set it in .env file.")
    print("[WARNING] Defaulting to 'password' for local development only.")
    NEO4J_PASSWORD = "password"

# NVIDIA NIM Configuration
NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY")
if not NVIDIA_API_KEY:
    print("[WARNING] NVIDIA_API_KEY not set in environment variables. Please set it in .env file.")
    # Try to get from nim_client
    try:
        from nim_client import NVIDIA_API_KEY as NIM_KEY
        if NIM_KEY:
            NVIDIA_API_KEY = NIM_KEY
    except:
        pass

NVIDIA_BASE_URL = os.getenv("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1")
MODEL_CHOICE = os.getenv("MODEL_CHOICE", "nvidia/nemotron-3-nano-30b-a3b")







from typing import List, Optional, Dict, Any, Union
import os
import sys
import json

# Define graph-related types/classes if Graphiti is not available (for static analysis)
try:
    from graphiti_core import Graphiti
    from graphiti_core.llm_client import LLMClient, LLMConfig
    from graphiti_core.embedder import EmbedderClient
    from neo4j import AsyncGraphDatabase # Direct connection for fixes
except ImportError:
    Graphiti = Any
    LLMClient = Any
    LLMConfig = Any
    EmbedderClient = Any
    AsyncGraphDatabase = Any

async def force_connectivity(session_id: str, paper_data: dict):
    """
    Deterministic Graph Construction.
    Manually creates hard-coded relationships for Metadata (Authors, Year) 
    and forces a Star Topology for extracted entities. 
    This ensures a base level of connectivity without relying on the LLM.
    """
    uri = NEO4J_URI
    auth = (NEO4J_USER, NEO4J_PASSWORD)
    
    title = paper_data.get('title', 'Unknown')
    year = paper_data.get('year')
    authors = paper_data.get('authors', [])
    if isinstance(authors, str): authors = [authors] # normalize
    
    # Use context manager for driver
    async with AsyncGraphDatabase.driver(uri, auth=auth) as driver:
        # 1. METADATA: Year
        if year:
            query_year = """
            MATCH (ep:Episode {group_id: $group_id, name: $title})
            MERGE (y:Year {value: $year})
            MERGE (ep)-[:PUBLISHED_IN]->(y)
            """
            await driver.execute_query(query_year, group_id=session_id, title=title, year=str(year))

        # 2. METADATA: Authors & Co-Authorship
        if authors:
            import itertools
            # Individual Authors
            query_author = """
            MATCH (ep:Episode {group_id: $group_id, name: $title})
            MERGE (a:Author {name: $author})
            MERGE (ep)-[:AUTHORED_BY]->(a)
            """
            clean_authors = []
            for author in authors:
                if author and len(author) < 50:
                    a_name = author.strip()
                    clean_authors.append(a_name)
                    await driver.execute_query(query_author, group_id=session_id, title=title, author=a_name)
            
            # Co-Authorship (Full Mesh)
            if len(clean_authors) > 1:
                query_co = """
                MERGE (a1:Author {name: $name1})
                MERGE (a2:Author {name: $name2})
                MERGE (a1)-[:CO_AUTHORED_WITH]->(a2)
                """
                for a1, a2 in itertools.combinations(clean_authors, 2):
                    await driver.execute_query(query_co, name1=a1, name2=a2)

        # 3. METADATA: Categories
        # Check structure_data as fallback (common in ArxivAdapter)
        struct = paper_data.get('structure_data')
        # Ensure struct is a dict (it might be a JSON string or None)
        if isinstance(struct, str):
            try:
                struct = json.loads(struct)
            except:
                struct = {}
        if not isinstance(struct, dict):
            struct = {}

        categories = paper_data.get('categories') or struct.get('categories') or struct.get('primary_category')
        
        if isinstance(categories, str): categories = [categories]
        
        if categories:
            query_cat = """
            MATCH (ep:Episode {group_id: $group_id, name: $title})
            MERGE (c:Category {name: $cat})
            MERGE (ep)-[:IN_CATEGORY]->(c)
            """
            for cat in categories:
                if cat: await driver.execute_query(query_cat, group_id=session_id, title=title, cat=str(cat))

        # 4. METADATA: DOI
        doi = paper_data.get('doi')
        if doi:
             query_doi = """
             MATCH (ep:Episode {group_id: $group_id, name: $title})
             MERGE (d:DOI {value: $doi})
             MERGE (ep)-[:HAS_DOI]->(d)
             """
             await driver.execute_query(query_doi, group_id=session_id, title=title, doi=str(doi))

        # 4. HEURISTIC: Connect Orphans (Episode -> Entity)
        query_star = """
        MATCH (ep:Episode {group_id: $group_id, name: $title})
        MATCH (e:Entity {group_id: $group_id})
        WHERE (e)-[:MENTIONED_IN]->(ep)
        MERGE (ep)-[:DISCUSSES]->(e)
        """
        await driver.execute_query(query_star, group_id=session_id, title=title)

        # 5. INFERENCE: Paper Similarity (Shared Entities)
        # Link papers that talk about the same things
        query_sim = """
        MATCH (this_ep:Episode {group_id: $group_id, name: $title})-[:DISCUSSES]->(common_entity)<-[:DISCUSSES]-(other_ep:Episode {group_id: $group_id})
        WHERE this_ep <> other_ep
        MERGE (this_ep)-[r:RELATED_TO]->(other_ep)
        ON CREATE SET r.weight = 1
        ON MATCH SET r.weight = r.weight + 1
        """
        await driver.execute_query(query_sim, group_id=session_id, title=title)
        
        print(f"DEBUG: Enforced FULL connectivity (Co-Authors, Similarity) for '{title}'")


class NVIDIAEmbedder(EmbedderClient):
    """Custom Embedder for NVIDIA NIM."""
    def __init__(self):
        pass

    async def create(self, input: Any = None, **kwargs) -> Any:
        from nim_client import get_async_client
        client = get_async_client("screening")
        # NVIDIA Embedding model
        model = "nvidia/nv-embedqa-e5-v5"
        
        # Support both 'input' and 'texts' (common in different Graphiti versions)
        text_input = input or kwargs.get("texts") or kwargs.get("input")
        
        if text_input is None:
             print(f"DEBUG: NVIDIAEmbedder.create received no input. Args: {kwargs}", file=sys.stderr)
             return None # Or raise? Graphiti might be testing connectivity.
        
        # Ensure input is a list if it's a single string
        if isinstance(text_input, str):
            text_input = [text_input]
        
        try:
            response = await client.embeddings.create(
                input=text_input,
                model=model,
                encoding_format="float",
                extra_body={"input_type": "passage", "truncate": "END"}
            )
            # EXTRACT EMBEDDINGS - return list of lists of floats
            embeddings = [d.embedding for d in response.data]
            return embeddings
        except Exception as e:
            print(f"Embedding error: {e}")
            raise e

    async def create_batch(self, input: List[str], **kwargs) -> Any:
        """Required by some versions of Graphiti for bulk operations."""
        return await self.create(input=input, **kwargs)

class NVIDIALLM(LLMClient):
    """
    Robust Custom LLM Client for NVIDIA NIM.
    Bypasses OpenAI-compatible 400 errors and heals JSON schema mismatches.
    """
    def __init__(self):
        from nim_client import MODELS
        self.max_tokens = 4096
        self.model = MODELS.get("minimax", "minimaxai/minimax-m2")
        self.cache_enabled = False
        self.config = None 

    async def generate_response(self, prompt: Union[str, List[Dict[str, str]]], **kwargs) -> Dict[str, Any]:
        """Wrapper for _generate_response matching expected interface."""
        return await self._generate_response(prompt, **kwargs)

    async def _generate_response(
        self, 
        prompt: Union[str, List[Dict[str, str]]], 
        *args,
        **kwargs
    ) -> Union[Dict[str, Any], str]:
        import sys
        import json
        
        # Determine if we should expect JSON
        prompt_str = str(prompt).upper()
        # Debugging: print prompt snippet
        print(f"DEBUG: PROMPT SNIPPET: {prompt_str[:200]}...")

        # Graphiti asks for specific keys or JSON format
        # Expanded keywords to catch singular forms
        json_keywords = ["JSON", "EXTRACTED_ENTITIES", "SCHEMA", "NODES", "EDGES", "EDGE", "RELATIONSHIPS", "RELATIONSHIP"]
        is_json_requested = any(k in prompt_str for k in json_keywords)
        
        from nim_client import get_async_client
        client = get_async_client("writing")
        
        messages = []
        if isinstance(prompt, list):
            # If prompt is already a list of messages, use it directly
            messages = prompt
        else:
            # If prompt is a string, construct messages
            # Check if dialogue is in args or kwargs
            context = kwargs.get("context", None)
            dialogue = kwargs.get("dialogue", None)
            
            # Fallback for positional arguments
            if len(args) > 0 and isinstance(args[0], str) and context is None:
                 context = args[0]
            if len(args) > 1 and isinstance(args[1], list) and dialogue is None:
                 dialogue = args[1]
            
            # Check specific request type
            edge_keywords = ["EDGES", "EDGE", "RELATIONSHIPS", "RELATIONSHIP", "EXTRACTEDEDGES"]
            is_edges_request = any(k in prompt_str for k in edge_keywords)

            if is_json_requested:
                if is_edges_request:
                    sys_content = (
                        "You are a Scientific Knowledge Extractor. Your goal is to identify ALL semantic relationships between entities in the text. "
                        "EXTRACT AT LEAST 15-30 RELATIONSHIPS PER PAPER. Be exhaustive.\n"
                        "USE SPECIFIC RELATIONS: 'USES_METHOD', 'ACHIEVES_RESULT', 'ADDRESSES_PROBLEM', 'EVALUATED_ON', 'PROPOSES_THEORY', 'CHALLENGES_CLAIM', 'SUPPORTED_BY'.\n\n"
                        "You MUST return ONLY a JSON object with the key 'edges'. "
                        "Structure: { 'edges': [ { 'source': 'Entity1', 'target': 'Entity2', 'relation': 'SPECIFIC_RELATION', 'fact': 'Contextual detail' }, ... ] }"
                        "Do not use markdown code blocks or any introductory text."
                    )
                else:
                    sys_content = (
                        "You are a Scientific Knowledge Extractor. Your goal is to identify core research elements from the text. "
                        "EXTRACT THE FOLLOWING ENTITIES: \n"
                        "1. METHODOLOGY: Algorithms, frameworks, or procedures used.\n"
                        "2. FINDING: Key discoveries, empirical results, or conclusions.\n"
                        "3. METRIC: Benchmarks, performance measures, or units of evaluation.\n"
                        "4. LIMITATION: Weaknesses or scope constraints identified by authors.\n"
                        "5. THEORY: Theoretical foundations or hypotheses.\n\n"
                        "You MUST return ONLY a JSON object with the key 'extracted_entities'. "
                        "Do not use markdown code blocks or any introductory text."
                    )
                
                messages.append({"role": "system", "content": sys_content})
            
            if context:
                messages.append({"role": "system", "content": f"Context: {context}"})
            
            if dialogue:
                try:
                    for msg in dialogue:
                        messages.append(msg)
                except TypeError:
                    pass
                    
            messages.append({"role": "user", "content": prompt})
        
        try:
            response = await client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.1,
                max_tokens=self.max_tokens
            )
            content = response.choices[0].message.content
            # Debugging the model output
            print(f"DEBUG: Model ({self.model}) raw content: {content[:300]}...")
            
            # --- Robust JSON Extraction ---
            # Try to parse JSON if requested OR if content looks like JSON
            content_stripped = content.strip()
            looks_like_json = (content_stripped.startswith("{") and content_stripped.endswith("}")) or \
                              ("```json" in content)
            
            if is_json_requested or looks_like_json:
                import re
                # 0. Clean model artifacts (<think>, ???)
                content = re.sub(r'<think>.*?</think>', '', content, flags=re.DOTALL).strip()
                if content.startswith("???"):
                    content = content[3:].strip()

                # Determine required key based on prompt context
                required_key = "extracted_entities"
                edge_keywords = ["EDGES", "EDGE", "RELATIONSHIPS", "RELATIONSHIP", "EXTRACTEDEDGES"]
                if any(k in prompt_str for k in edge_keywords):
                     required_key = "edges"

                # 1. Strip markdown
                if "```json" in content:
                    content = content.split("```json")[1].split("```")[0].strip()
                elif "```" in content:
                    parts = content.split("```")
                    if len(parts) > 1:
                        content = parts[1].strip()
                
                # 2. Extract first { and last } if it's still messy
                if "{" in content and "}" in content:
                    content = content[content.find("{"):content.rfind("}")+1]

                try:
                    data = json.loads(content)
                    
                    # --- Content-based Heuristic for Key Determination ---
                    # Sometimes prompt detection fails, so we check the actual data structure.
                    detected_edges = False
                    
                    # Helper to check if an item looks like an edge
                    def is_edge_item(item):
                        return isinstance(item, dict) and ("source" in item and "target" in item)
                    
                    # Normalize list vs dict
                    items_list = []
                    if isinstance(data, list):
                        items_list = data
                        data = {} # Convert to dict wrapper
                    elif isinstance(data, dict):
                        # Try to find the main list
                        for key in ["edges", "extracted_entities", "entities", "nodes", "relationships", "results"]:
                            if key in data and isinstance(data[key], list):
                                items_list = data[key]
                                break
                    
                    # Check the content of the list
                    if items_list and len(items_list) > 0:
                        # Check first item to guess type
                        if is_edge_item(items_list[0]):
                            detected_edges = True
                    elif is_edges_request:
                        # If list is empty but we requested edges, assume it's edges logic
                        detected_edges = True

                    # Assign content to the correct key based on detection
                    if detected_edges:
                        data["edges"] = items_list
                        # Pydantic Fallback: If validator asks for entities, give empty list
                        if "extracted_entities" not in data: data["extracted_entities"] = []
                    else:
                        data["extracted_entities"] = items_list
                        # Pydantic Fallback
                        if "edges" not in data: data["edges"] = []
                    
                    # Double check to ensure NO missing keys for any validator
                    if "edges" not in data: data["edges"] = []
                    if "extracted_entities" not in data: data["extracted_entities"] = []

                    return data

                except json.JSONDecodeError:
                    print(f"DEBUG: JSON Parse Error in LLM response: {content[:200]}", file=sys.stderr)
                    if is_json_requested: return {"extracted_entities": [], "edges": []}
            
            # If not JSON requested and parsing failed/skipped, return string
            return content

        except Exception as e:
            print(f"LLM Generation error: {e}", file=sys.stderr)
            # Try to guess fallback based on prompt if we can, otherwise default to entities
            if is_json_requested:
                 return {"extracted_entities": [], "edges": []}
            return "Error generating response."

# Workaround for Graphiti's internal checks if needed
os.environ["OPENAI_API_KEY"] = NVIDIA_API_KEY
os.environ["OPENAI_BASE_URL"] = NVIDIA_BASE_URL

async def initialize_graphiti():
    """
    Initialize the Graphiti client with a robust Custom NVIDIA adapter.
    Returns a Graphiti instance connected to Neo4j.
    """
    try:
        llm_client = NVIDIALLM()
        embedder_client = NVIDIAEmbedder()
        
        graphiti = Graphiti(
            uri=NEO4J_URI,
            user=NEO4J_USER,
            password=NEO4J_PASSWORD,
            llm_client=llm_client,
            embedder=embedder_client,
        )
        
        # Build indices (run once or on startup)
        await graphiti.build_indices_and_constraints()
        
        return graphiti
        
    except ImportError as e:
        print(f"Warning: graphiti-core not installed. Error: {e}")
        return None
    except Exception as e:
        print(f"Error initializing Graphiti: {e}")
        # Detailed Diagnostics
        try:
            from neo4j import GraphDatabase
            print(f"DIAGNOSTIC: Testing raw connection to {NEO4J_URI}...")
            driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
            driver.verify_connectivity()
            print("DIAGNOSTIC: Raw connection SUCCESSFUL. The issue is likely within Graphiti initialization or indexing.")
            driver.close()
        except Exception as conn_err:
             print(f"DIAGNOSTIC: Raw connection FAILED: {conn_err}")
             print(f"Ensure Neo4j is running and accessible at {NEO4J_URI}")
             
        return None


async def graph_node(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    LangGraph node that processes approved papers and adds them to the knowledge graph.
    Extracts entities and relationships from paper content.
    """
    print("--- Graph Agent: Building Knowledge Graph ---")
    
    if isinstance(state, dict):
        papers = state.get("papers", [])
        session_id = state.get("graph_session_id")
        reasoning_traces = state.get("reasoning_traces", [])
    else:
        papers = state.papers
        session_id = state.graph_session_id
        reasoning_traces = state.reasoning_traces
        
    # Ensure papers are dict-like for easy access
    papers_dict = [p.model_dump() if not isinstance(p, dict) else p for p in papers]
    approved_papers = [p for p in papers_dict if p.get("status") == "approved" and p.get("content")]
    
    if not approved_papers:
        print(f"DEBUG: No approved papers found. Total papers in state: {len(papers_dict)}")
        if papers_dict:
            print(f"DEBUG: Statuses: {[p.get('status') for p in papers_dict]}")
            print(f"DEBUG: Content presence: {[bool(p.get('content')) for p in papers_dict]}")
        return {"current_step": "write"}
    
    if not session_id:
        session_id = f"research_{uuid.uuid4().hex[:8]}"
    
    graphiti = await initialize_graphiti()
    
    if graphiti is None:
        print("Graphiti not available.")
        return {
            "graph_session_id": session_id,
            "current_step": "write",
            "reasoning_traces": reasoning_traces + ["Graph Agent: Skipped (Graphiti unavailable)"]
        }

    try:
        from datetime import datetime
        import asyncio
        
        # Semaphore to limit concurrency to 5 papers at a time to avoid rate limits
        sem = asyncio.Semaphore(5)
        
        async def process_paper(paper):
            async with sem:
                # Improved episode content for deep extraction
                authors_val = paper.get('authors', [])
                authors_str = ", ".join(authors_val) if isinstance(authors_val, list) else str(authors_val)

                # Prioritize full content but fall back to abstract
                main_text = paper.get('content', '') or paper.get('abstract', '')
                content_preview = main_text[:5000] # Increased context window
                
                episode_content = (
                    f"DOCUMENT TITLE: {paper.get('title', 'Unknown')}\n"
                    f"AUTHORS: {authors_str}\n"
                    f"PUBLICATION YEAR: {paper.get('year', 'N/A')}\n\n"
                    f"RESEARCH CONTENT:\n{content_preview}\n\n"
                    f"INSTRUCTIONS FOR EXTRACTION:\n"
                    f"1. EXTRACT DETAILED SEMANTIC RELATIONSHIPS (Triples). Goal: 15-30 relationships per paper.\n"
                    f"2. CONNECT entities using specific verbs: 'USES_ALGORITHM', 'ACHIEVES_ACCURACY', 'ADDRESSES_PROBLEM', 'PROPOSES_FRAMEWORK', 'EVALUATED_ON_DATASET'.\n"
                    f"3. AVOID generic relationships like 'related_to'. Be specific.\n"
                    f"4. Link findings to the PAPER TITLE."
                )
                
                print(f">>> INDEXING PAPER: '{paper.get('title')}' (Group ID: {session_id})")
                
                # Add episode to the graph with reference_time
                try:
                    await graphiti.add_episode(
                        name=paper.get('title', 'Untitled Paper'),
                        episode_body=episode_content,
                        source_description="Scientific Paper from SciMind Research",
                        reference_time=datetime.now(),
                        group_id=session_id,
                    )
                    print(f"SUCCESS: Added to graph: {paper.get('title', 'Untitled')}")
                    
                    # --- Force Connectivity ---
                    try:
                        await force_connectivity(session_id, paper)
                    except Exception as force_err:
                         print(f"Warning: force_connectivity failed for {paper.get('title')}: {force_err}")
                except Exception as episode_err:
                    # Defensive: log the error, include a snippet of the episode content
                    import traceback
                    traceback.print_exc()
                    print(f"ERROR: Failed adding episode for paper '{paper.get('title', 'Untitled')}'. Continuing with next paper.")
                    # Add a trace so the UI/backend can show which paper failed (handled in aggregator)

        # Parallel Execution
        await asyncio.gather(*[process_paper(p) for p in approved_papers])
        
        # Close the connection
        await graphiti.close()
        
        return {
            "graph_session_id": session_id,
            "current_step": "write",
            "reasoning_traces": reasoning_traces + [
                f"Graph Agent: Added {len(approved_papers)} papers to knowledge graph (session: {session_id})"
            ]
        }
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f"Error in graph construction: {e}")
        return {
            "graph_session_id": session_id,
            "current_step": "write",
            "reasoning_traces": reasoning_traces + [f"Graph Agent Error: {str(e)}"]
        }


async def query_graph(session_id: str, query: str) -> List[Dict[str, Any]]:
    """
    Query the knowledge graph for semantic relationships.
    Uses Graphiti's hybrid search (semantic + graph traversal).
    
    Args:
        session_id: The research session ID to scope the query
        query: Natural language query
        
    Returns:
        List of relevant facts/relationships from the graph
    """
    graphiti = await initialize_graphiti()
    
    if graphiti is None:
        return []
    
    try:
        # Search for relevant edges (relationships) in the graph
        results = await graphiti.search(
            query=query,
            group_ids=[session_id],  # Scope to this research session
            num_results=10
        )
        
        await graphiti.close()
        
        # Format results
        formatted = []
        for edge in results.edges:
            formatted.append({
                "fact": edge.fact,
                "source": edge.source_node.name if edge.source_node else None,
                "target": edge.target_node.name if edge.target_node else None,
                "created_at": str(edge.created_at) if edge.created_at else None
            })
        
        return formatted
        
    except Exception as e:
        print(f"Error querying graph: {e}")
        return []
