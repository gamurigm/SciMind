"""
Test script for SciMind API
Tests the Human-in-the-Loop workflow
"""
import requests
import json

BASE_URL = "http://localhost:8005"

def test_plan():
    """Step 1: Generate a research plan"""
    print("=" * 50)
    print("STEP 1: Generating Research Plan")
    print("=" * 50)
    
    response = requests.post(
        f"{BASE_URL}/api/research/plan",
        json={"query": "Machine Learning for Climate Change"}
    )
    
    if response.status_code == 200:
        data = response.json()
        print(f"Session ID: {data['session_id']}")
        # Skip printing full plan to avoid unicode errors
        # plan = data['plan_markdown'].encode('ascii', 'ignore').decode('ascii')
        # print(f"\nGenerated Plan:\n{plan}")
        # print(f"\nSub-questions: {data['sub_questions']}")
        print("Plan Generated successfully.")
        return data['session_id']
    else:
        print(f"Error: {response.status_code}")
        print(response.text)
        return None

def test_execute(session_id: str):
    """Step 2: Execute the approved plan"""
    print("\n" + "=" * 50)
    print("STEP 2: Executing Approved Plan")
    print("=" * 50)
    
    response = requests.post(
        f"{BASE_URL}/api/research/execute",
        json={"session_id": session_id, "approved": True}
    )
    
    if response.status_code == 200:
        data = response.json()
        print(f"Status: {data['status']}")
        print(f"Papers Found: {data['papers_found']}")
        print(f"Papers Approved: {data['papers_approved']}")
        
        # Save full content to a Markdown file
        with open("resultado_investigacion.md", "w", encoding="utf-8") as f:
            f.write(f"# Resultado de Investigación: {data.get('query', 'Sin título')}\n\n")
            f.write(f"**Session ID:** {session_id}\n")
            f.write(f"**Graph Session:** {data.get('graph_session_id', 'N/A')}\n\n")
            
            f.write("## Secciones Generadas\n\n")
            for section, content in data.get('draft_sections', {}).items():
                f.write(f"### {section}\n")
                f.write(f"{content}\n\n")
            
            # Add References Section in APA
            f.write("## Referencias (APA Format)\n\n")
            papers = data.get("papers", [])
            if papers:
                for p in papers:
                    authors_str = ", ".join(p.get("authors", []))
                    if len(p.get("authors", [])) > 7:
                        authors_str = ", ".join(p.get("authors", [])[:6]) + ", ... " + p.get("authors", [])[-1]
                    
                    year = p.get("year", "n.d.")
                    title = p.get("title", "Untitled")
                    url = p.get("url", "")
                    
                    apa_ref = f"{authors_str} ({year}). *{title}*. arXiv. [Link]({url})\n\n"
                    f.write(apa_ref)
            else:
                f.write("No se encontraron referencias aprobadas.\n")
        
        print("\n[OK] El texto completo con referencias APA ha sido guardado en 'resultado_investigacion.md'")
        return data
    else:
        print(f"Error: {response.status_code}")
        print(response.text)
        return None

if __name__ == "__main__":
    # Test health
    health = requests.get(f"{BASE_URL}/health")
    print(f"API Health: {health.json()}\n")
    
    # Run the workflow
    session_id = test_plan()
    
    if session_id:
        print("\n\nAutomatically approving plan...")
        test_execute(session_id)
