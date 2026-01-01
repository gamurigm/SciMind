from app.services.visualization_service import VisualizationService
import os

def test_visualizations():
    # Mock data
    mock_papers = [
        {"title": "AI in healthcare", "year": 2021, "source": "arxiv", "abstract": "Artificial intelligence is revolutionizing healthcare with deep learning and data analysis.", "relevance_score": 0.8},
        {"title": "Deep learning models", "year": 2022, "source": "scopus", "abstract": "New deep learning models for image recognition and medical diagnosis.", "relevance_score": 0.9},
        {"title": "Machine learning in medicine", "year": 2021, "source": "arxiv", "abstract": "Machine learning applications in medicine and drug discovery.", "relevance_score": 0.75},
        {"title": "Sustainable AI", "year": 2023, "source": "ieee", "abstract": "Environmental impact of large scale AI training and sustainable solutions.", "relevance_score": 0.85},
        {"title": "Healthcare robotics", "year": 2020, "source": "scopus", "abstract": "Robots in healthcare assisting surgery and patient care.", "relevance_score": 0.7},
        {"title": "Advanced deep learning", "year": 2024, "source": "arxiv", "abstract": "Exploring advanced deep learning architectures.", "relevance_score": 0.95}
    ]
    
    mock_prisma = {
        "identification": {"count": 100},
        "screening": {"count": 60},
        "eligibility": {"count": 20},
        "included": {"count": 6}
    }
    
    session_id = "test_viz_session"
    viz_service = VisualizationService()
    
    print(f"Generando visualizaciones para session: {session_id}...")
    results = viz_service.generate_all_visualizations(session_id, mock_papers, mock_prisma)
    
    print("\nResultados:")
    for key, path in results.items():
        print(f"- {key}: {path}")

if __name__ == "__main__":
    if not os.path.exists("app"):
        print("Error: Ejecuta el script desde la raíz del proyecto.")
    else:
        test_visualizations()
        print("\nPrueba completada. Revisa la carpeta 'outputs/test_viz_session/visualizations/'")
