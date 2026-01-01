import asyncio
import os
from dotenv import load_dotenv
from agents.graph_agent import graph_node

load_dotenv()

async def test_deep_extraction():
    print("=== STARTING DEEP EXTRACTION TEST ===")
    
    # Synthetic paper based on the Mesa framework example from user screenshot
    test_paper = {
        "title": "Agent-based Modeling with Mesa: A Python Framework",
        "authors": ["Jackie Kazil", "David Masad", "Andrew Crooks"],
        "year": "2020",
        "abstract": "This paper introduces Mesa, an open-source Python library for agent-based modeling (ABM).",
        "content": """
        Mesa is a modular framework for building agent-based models. 
        Mesa provides three core components: the Model, the Agent, and the Scheduler. 
        It uses the NumPy and Pandas libraries for data manipulation and visualization.
        
        METHODOLOGY:
        We implemented a simulation of the Schelling segregation model using the Mesa Framework.
        The simulation uses a 2D grid where agents interact based on a tolerance threshold.
        
        FINDINGS:
        The results show that even minor individual preferences for similar neighbors (tolerance < 30%) 
        resulted in high levels of global segregation (index > 0.8).
        
        METRICS:
        We measured the 'Segregation Index' (SI) to quantify the spatial pattern. 
        The SI reached a stable equilibrium after 100 timesteps in all test cases.
        """
    }
    
    # We will test the core extraction function (without Neo4j if possible, or just raw LLM call)
    # The run_graphiti_extraction function in graph_agent usually needs Graphiti.
    # I will call the NVIDIALLM directly to show what it extracts now.
    
    from agents.graph_agent import NVIDIALLM
    llm = NVIDIALLM()
    
    # Reconstructing the prompt that run_graphiti_extraction would send
    authors_str = ", ".join(test_paper['authors'])
    episode_content = (
        f"DOCUMENT TITLE: {test_paper.get('title')}\n"
        f"AUTHORS: {authors_str}\n"
        f"PUBLICATION YEAR: {test_paper.get('year')}\n\n"
        f"RESEARCH CONTENT:\n{test_paper.get('content')}\n\n"
        f"INSTRUCTIONS FOR EXTRACTION:\n"
        f"Focus on extracting specific findings, methodologies, and metrics mentioned in the RESEARCH CONTENT. "
        f"Link these findings back to the DOCUMENT TITLE and AUTHORS."
    )
    
    print("\n[STEP 1] Generating Extraction via NVIDIA LLM (Minimax-M2)...")
    try:
        data = await llm.generate_response(episode_content, is_json_requested=True)
    except Exception as e:
        print(f"ERROR calling LLM: {e}")
        return

    print("\n[STEP 2] Extraction Result:")
    import json
    try:
        # Check if we got a dict or string
        if isinstance(data, dict):
            print(json.dumps(data, indent=2))
            entities = data.get('extracted_entities', [])
        else:
            print(f"Data is not a dict: type={type(data)}, content={str(data)[:500]}")
            entities = []
            
        print(f"\nTotal entities extracted: {len(entities)}")
        
        has_scientific = any(e.get('type') in ['METHODOLOGY', 'FINDING', 'METRIC'] for e in entities)
        if has_scientific:
            print("\n✅ SUCCESS: Scientific types (METHODOLOGY/FINDING/METRIC) detected!")
        else:
            print("\n❌ FAILURE: Still getting shallow generic types or no scientific nodes.")
            
    except Exception as e:
        print(f"Test script error during verification: {e}")
        print(f"Raw data received: {data}")

if __name__ == "__main__":
    asyncio.run(test_deep_extraction())
