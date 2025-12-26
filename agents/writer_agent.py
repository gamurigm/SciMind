from ..nim_client import get_base_client, MODELS

def writer_node(state: dict):
    print("--- Writer Agent: Drafting SLR ---")
    papers = [p for p in state.get("papers", []) if p.get("status") == "approved"]
    query = state.get("query")
    
    if not papers:
        print("No approved papers to write about.")
        return {
            "draft_sections": {"Error": "No papers were approved for the review."},
            "current_step": "complete"
        }
    
    client = get_base_client()
    model = MODELS["writing"]
    
    # Prepare context (limited to avoid massive prompt for now)
    context = ""
    for p in papers:
        context += f"Paper: {p['title']}\nSummary: {p['abstract']}\nKey Data: {p.get('content', '')[:500]}\n\n"
    
    sections = ["Introduction", "Synthesized Review", "Conclusion"]
    draft = {}
    
    for section in sections:
        print(f"Writing section: {section}...")
        prompt = f"""
        You are a generic academic writer powered by Devstral 2 (123B).
        Goal: Write the '{section}' section for a Systematic Literature Review on "{query}".
        
        References Available:
        {context}
        
        Instructions:
        - Write a cohesive, academic text for the {section}.
        - Integreate findings from the provided papers.
        - Cite papers by title.
        """
        
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3, # Low temp for factual writing
                max_tokens=2048
            )
            draft[section] = response.choices[0].message.content
        except Exception as e:
            print(f"Error writing {section}: {e}")
            draft[section] = "Generation failed."
    
    return {
        "draft_sections": draft,
        "current_step": "complete"
    }
