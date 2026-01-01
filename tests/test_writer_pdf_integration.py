import asyncio
import os
from agents.writer_agent import writer_node
import app.services.latex_service as latex_service


def test_writer_node_generates_pdf(monkeypatch, tmp_path, latex_template, fake_model_client):
    # Create a dummy image that visualization will point to
    img = tmp_path / "yearly_trend.png"
    img.write_text("PNGDATA")

    # Monkeypatch VisualizationService.plot_yearly_trend to return our image path
    from app.services.visualization_service import VisualizationService

    monkeypatch.setattr(VisualizationService, 'plot_yearly_trend', lambda self, d, df: str(img))

    # Ensure template directory exists as writer_node will copy images there
    tpl_dir = tmp_path / "Latex_IEEE_template"
    tpl_dir.mkdir(exist_ok=True)
    latex_service.TEMPLATE_PATH = str(tpl_dir)

    # Monkeypatch generate_and_compile_pdf to return a fake pdf path inside isolated cwd
    fake_out_pdf = tmp_path / "outputs" / "SLR_session_fake.pdf"
    fake_out_pdf.parent.mkdir()
    fake_out_pdf.write_text("PDF")

    # writer_node imported generate_and_compile_pdf directly, patch there
    import agents.writer_agent as wa
    monkeypatch.setattr(wa, 'generate_and_compile_pdf', lambda **kwargs: {"status": "ok", "pdf": str(fake_out_pdf)})

    # Build minimal state with one approved paper
    state = {
        "papers": [
            {
                "id": "P1",
                "title": "Test Paper",
                "authors": ["A Author"],
                "year": 2024,
                "abstract": "Resumen.",
                "status": "approved",
                "url": "https://example.com"
            }
        ],
        "query": "Test Query",
        "graph_session_id": "session"
    }

    result = asyncio.run(writer_node(state))
    assert isinstance(result, dict)
    docs = result.get('documents', [])
    # Expect at least one pdf document recorded
    assert any(d.type == 'pdf' for d in docs)
