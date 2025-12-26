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


async def initialize_graphiti():
    """
    Initialize the Graphiti client with NVIDIA NIM as the LLM provider.
    Returns a Graphiti instance connected to Neo4j.
    """
    try:
        from graphiti_core import Graphiti
        from graphiti_core.llm_client import LLMClient, LLMConfig
        from graphiti_core.embedder import EmbedderClient, EmbedderConfig
        
        # Configure LLM to use NVIDIA NIM (OpenAI-compatible API)
        llm_config = LLMConfig(
            api_key=NVIDIA_API_KEY,
            base_url=NVIDIA_BASE_URL,
            model=MODEL_CHOICE,
        )
        llm_client = LLMClient(config=llm_config)
        
        # For embeddings, we need a model that supports embeddings
        # NVIDIA NIM has embedding models, but if not available, we can use a fallback
        # Using the same endpoint but you may need to configure a specific embedding model
        embedder_config = EmbedderConfig(
            api_key=NVIDIA_API_KEY,
            base_url=NVIDIA_BASE_URL,
            # Note: You may need to use a specific embedding model from NVIDIA
            # For now, using the same model (may not work for all models)
        )
        embedder_client = EmbedderClient(config=embedder_config)
        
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
        print(f"Warning: graphiti-core not installed or missing dependency. Error: {e}")
        print("Run: pip install graphiti-core")
        return None
    except Exception as e:
        print(f"Error initializing Graphiti: {e}")
        # Fallback: Try with default configuration (will use OpenAI if OPENAI_API_KEY is set)
        try:
            from graphiti_core import Graphiti
            graphiti = Graphiti(
                uri=NEO4J_URI,
                user=NEO4J_USER,
                password=NEO4J_PASSWORD,
            )
            await graphiti.build_indices_and_constraints()
            return graphiti
        except Exception as fallback_error:
            print(f"Fallback also failed: {fallback_error}")
            return None


async def graph_node(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    LangGraph node that processes approved papers and adds them to the knowledge graph.
    Extracts entities and relationships from paper content.
    """
    print("--- Graph Agent: Building Knowledge Graph ---")
    
    papers = state.get("papers", [])
    approved_papers = [p for p in papers if p.get("status") == "approved" and p.get("content")]
    
    if not approved_papers:
        print("No approved papers with content to process.")
        return {"current_step": "write"}
    
    # Generate or retrieve session ID for this research
    session_id = state.get("graph_session_id")
    if not session_id:
        session_id = f"research_{uuid.uuid4().hex[:8]}"
    
    graphiti = await initialize_graphiti()
    
    if graphiti is None:
        print("Graphiti not available. Skipping graph construction.")
        return {
            "graph_session_id": session_id,
            "current_step": "write",
            "reasoning_traces": state.get("reasoning_traces", []) + ["Graph Agent: Skipped (Graphiti unavailable)"]
        }
    
    try:
        for paper in approved_papers:
            # Create an episode for each paper
            # Episodes are the primary unit of data in Graphiti
            episode_content = f"""
            Paper: {paper.get('title', 'Unknown')}
            Authors: {', '.join(paper.get('authors', []))}
            Year: {paper.get('year', 'N/A')}
            
            Abstract: {paper.get('abstract', '')}
            
            Content: {paper.get('content', '')[:5000]}  # Limit content size
            """
            
            # Add episode to the graph
            # Graphiti will automatically extract entities and relationships
            await graphiti.add_episode(
                name=paper.get('title', 'Untitled Paper'),
                episode_body=episode_content,
                source_description="Scientific Paper from SciMind Research",
                group_id=session_id,  # Group all papers in this research together
            )
            
            print(f"Added paper to graph: {paper.get('title', 'Untitled')}")
        
        # Close the connection
        await graphiti.close()
        
        return {
            "graph_session_id": session_id,
            "current_step": "write",
            "reasoning_traces": state.get("reasoning_traces", []) + [
                f"Graph Agent: Added {len(approved_papers)} papers to knowledge graph (session: {session_id})"
            ]
        }
        
    except Exception as e:
        print(f"Error in graph construction: {e}")
        return {
            "graph_session_id": session_id,
            "current_step": "write",
            "reasoning_traces": state.get("reasoning_traces", []) + [f"Graph Agent Error: {str(e)}"]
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
