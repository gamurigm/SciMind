import asyncio
import os

from agents.writer_agent import writer_node


def test_writer_only_runs_and_creates_documents(monkeypatch, tmp_path, latex_template, fake_model_client):
    # Create a dummy image that visualization will point to
    img = tmp_path / "yearly_trend.png"
    img.write_text("PNGDATA")

    # Monkeypatch VisualizationService.plot_yearly_trend to return our image path
    from app.services.visualization_service import VisualizationService
    monkeypatch.setattr(VisualizationService, 'plot_yearly_trend', lambda self, d, df: str(img))

    # Ensure template directory exists as writer_node will copy images there
    tpl_dir = tmp_path / "Latex_IEEE_template"
    tpl_dir.mkdir(exist_ok=True)

    # Patch the template path used by latex_service via fixture
    import app.services.latex_service as latex_service
    latex_service.TEMPLATE_PATH = str(tpl_dir)

    # Prepare fake pdf and patch generate_and_compile_pdf in writer_agent module
    fake_out_pdf = tmp_path / "outputs" / "SLR_test_session.pdf"
    fake_out_pdf.parent.mkdir()
    fake_out_pdf.write_text("PDFDATA")
    import agents.writer_agent as wa
    monkeypatch.setattr(wa, 'generate_and_compile_pdf', lambda **kwargs: {"status": "ok", "pdf": str(fake_out_pdf)})

    # Minimal state using dicts for papers
    state = {
        'papers': [
            {
                'id': 'p1', 'title': 'Deep Learning in Nuclear Medicine',
                'url': 'http://example.com/1', 'abstract': 'The impact of LLMs on nuclear medicine is profound.',
                'authors': ['Alberts, I.', 'Mercolli, L.'], 'year': 2023, 'source': 'arxiv', 'status': 'approved',
                'content': '# Deep Learning in Nuclear Medicine\n\nThis paper discusses how LLMs transform diagnosis...'
            },
            {
                'id': 'p2', 'title': 'Transformers vary in efficiency',
                'url': 'http://example.com/2', 'abstract': 'Comparison of transformer architectures.',
                'authors': ['Vaswani, A.'], 'year': 2017, 'source': 'arxiv', 'status': 'approved',
                'content': '# Transformers\n\nAttention is all you need...'
            }
        ],
        'query': 'Impact of LLMs on Science',
        'protocol': {
            'research_topic': 'Generative AI in Medicine',
            'research_questions': [{'id': 'RQ1', 'question': 'How does GenAI affect diagnostics?'}]
        },
        'graph_session_id': 'test_session_123',
        'sub_questions': ['What are the risks?', 'What are the benefits?'],
        'documents': []
    }

    result = asyncio.run(writer_node(state))
    assert isinstance(result, dict)
    docs = result.get('documents', [])
    assert any(d.type == 'markdown' for d in docs) or any(d.get('type') == 'markdown' for d in docs)
    # PDF doc should be recorded
    assert any(getattr(d, 'type', None) == 'pdf' or d.get('type') == 'pdf' for d in docs)
