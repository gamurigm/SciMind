import os
import shutil
import app.services.latex_service as latex_service


def test_sanitize_markdown_to_latex_basic():
    src = "This is **bold** and *italic* and a [link](https://example.com) & % $ _ # { } ~"
    out = latex_service.sanitize_markdown_to_latex(src)
    # The sanitizer converts bold/italic and then escapes braces, so
    # check for the command and escaped braces.
    assert "\\textbf" in out
    assert "\\textit" in out
    assert "\\href" in out
    # check some escaped characters
    assert "\\&" in out
    assert "\\%" in out
    assert "\\$" in out


def test_generate_and_compile_pdf_copies_pdf(tmp_path, monkeypatch, latex_template):
    # Prepare a fake pdf that compile_pdf will 'return'
    fake_pdf = latex_template / "generated.pdf"
    fake_pdf.write_text("PDFDATA")

    # Monkeypatch compile_pdf to return our fake pdf path
    monkeypatch.setattr(latex_service, 'compile_pdf', lambda job_basename, cwd=None: str(fake_pdf))

    # Call generation which will copy pdf into outputs dir under cwd (isolated by fixture)
    res = latex_service.generate_and_compile_pdf(session_id="s1", title="T", author="A", latex_content="X", bib_content="Y")
    assert res.get('status') == 'ok'
    assert res.get('pdf')
    assert os.path.exists(res.get('pdf'))

    # Ensure outputs contains the copied pdf
    assert 'outputs' in os.listdir(os.getcwd())
