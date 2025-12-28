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
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "password")

# NVIDIA NIM Configuration
NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY", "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")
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
except ImportError:
    Graphiti = Any
    LLMClient = Any
    LLMConfig = Any
    EmbedderClient = Any


class NVIDIAEmbedder(EmbedderClient):
    """Custom Embedder for NVIDIA NIM."""
    def __init__(self):
        pass

    async def create(self, input: Any = None, **kwargs) -> Any:
        from nim_client import get_async_client
        client = get_async_client()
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
        self.max_tokens = 4096
        self.model = os.getenv("MODEL_CHOICE", "meta/llama-3.1-70b-instruct") # meta/llama-3.1-70b-instruct or similar
        self.cache_enabled = False
        self.config = None 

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
        is_json_requested = "JSON" in prompt_str or "EXTRACTED_ENTITIES" in prompt_str
        
        from nim_client import get_async_client
        client = get_async_client()
        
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
                 
            if is_json_requested:
                messages.append({
                    "role": "system", 
                    "content": "You are a knowledge graph extractor. You MUST return ONLY a JSON object. "
                               "The object MUST contain a key 'extracted_entities' which is a list of extracted facts/entities. "
                               "Do not use markdown code blocks or any introductory text."
                })
            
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
            
            if not is_json_requested:
                return content

            # --- Robust JSON Extraction ---
            # 1. Strip markdown
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()
            
            # 2. Extract first { and last } if it's still messy
            if "{" in content and "}" in content:
                content = content[content.find("{"):content.rfind("}")+1]

            # 3. Parse and Heal
            try:
                data = json.loads(content)
                
                # If it's a list, wrap it as expected by Graphiti
                if isinstance(data, list):
                    data = {"extracted_entities": data}
                
                # If it's a dict but missing 'extracted_entities' key, try to heal it
                if isinstance(data, dict) and "extracted_entities" not in data:
                    healed = False
                    for key in ["entities", "nodes", "items", "results", "facts"]:
                        if key in data and isinstance(data[key], list):
                            data["extracted_entities"] = data.pop(key)
                            healed = True
                            break
                    
                    if not healed:
                        # Find the first list in the dict
                        for key, value in data.items():
                            if isinstance(value, list):
                                data["extracted_entities"] = value
                                healed = True
                                break
                    
                    if not healed:
                        # Final empty fallback for the required key
                        data["extracted_entities"] = []
                
                # RETURN DICT DIRECTLY - Graphiti seems to want mapping for ** unpacking
                return data

            except json.JSONDecodeError:
                print(f"DEBUG: JSON Parse Error in LLM response: {content[:200]}", file=sys.stderr)
                return {"extracted_entities": []}

        except Exception as e:
            print(f"LLM Generation error: {e}", file=sys.stderr)
            return {"extracted_entities": []} if is_json_requested else "Error generating response."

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
        print("No approved papers with content to process.")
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
        
        for paper in approved_papers:
            # Create an episode for each paper
            episode_content = f"""
            Paper: {paper.get('title', 'Unknown')}
            Authors: {', '.join(paper.get('authors', [])) if isinstance(paper.get('authors'), list) else paper.get('authors', 'Unknown')}
            Year: {paper.get('year', 'N/A')}
            
            Abstract: {paper.get('abstract', '')}
            
            Content: {paper.get('content', '')[:5000]}
            """
            
            # Add episode to the graph with reference_time
            await graphiti.add_episode(
                name=paper.get('title', 'Untitled Paper'),
                episode_body=episode_content,
                source_description="Scientific Paper from SciMind Research",
                reference_time=datetime.now(),
                group_id=session_id,
            )
            
            print(f"Added paper to graph: {paper.get('title', 'Untitled')}")
        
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
