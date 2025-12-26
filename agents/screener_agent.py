from ..nim_client import get_base_client, MODELS
import json

def screener_node(state: dict):
    print("--- Screener Agent: Filtering Papers ---")
    papers = state.get("papers", [])
    query = state.get("query")
    
    client = get_base_client()
    model = MODELS["screening"]
    
    screened_papers = []
    
    for paper in papers:
        # Skip if already processed
        if paper.get("status") != "pending":
            screened_papers.append(paper)
            continue
            
        prompt = f"""
        Research Topic: "{query}"
        
        Paper Title: "{paper['title']}"
        Abstract: "{paper['abstract']}"
        
        Task:
        Determine if this paper is highly relevant to the topic and worth reading in full.
        Return strictly a JSON object:
        {{
            "relevant": true,
            "score": 0.9,
            "reason": "Directly addresses..."
        }}
        """
        
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1,
                max_tokens=512
            )
            content = response.choices[0].message.content
            # Clean potential markdown
            clean_content = content.replace("```json", "").replace("```", "").strip()
            try:
                result = json.loads(clean_content)
                is_relevant = result.get("relevant", False)
                # Ensure boolean
                if isinstance(is_relevant, str):
                    is_relevant = is_relevant.lower() == 'true'
                
                paper["status"] = "approved" if is_relevant else "rejected"
                paper["relevance_score"] = float(result.get("score", 0))
                paper["relevance_reason"] = result.get("reason", "")
            except:
                # Fallback if json parse fails
                print(f"Failed to parse JSON for {paper['title']}")
                
        except Exception as e:
            print(f"Screening error for {paper['title']}: {e}")
            
        screened_papers.append(paper)
        
    approved_count = len([p for p in screened_papers if p["status"] == "approved"])
    print(f"Screening complete. Approved: {approved_count}/{len(papers)}")
    
    return {
        "papers": screened_papers,
        "current_step": "parse"
    }
