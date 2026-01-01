import pytest
import os
import types

import app.services.latex_service as latex_service


@pytest.fixture(autouse=True)
def isolate_cwd(tmp_path, monkeypatch):
    # Use a temp cwd for all tests to avoid polluting repo outputs
    monkeypatch.chdir(tmp_path)
    return tmp_path


@pytest.fixture()
def latex_template(tmp_path):
    tpl_dir = tmp_path / "Latex_IEEE_template"
    tpl_dir.mkdir()
    main_tpl = tpl_dir / "MTT_IEEE_Final.tex"
    main_tpl.write_text("""
[[TITLE]]
[[AUTHOR]]
[[THANKS]]
[[JOURNAL]]
[[HEADER_TITLE]]
""")
    # Point the service to this path
    latex_service.TEMPLATE_PATH = str(tpl_dir)
    return tpl_dir


class FakeResponse:
    def __init__(self, text):
        self.choices = [types.SimpleNamespace(message=types.SimpleNamespace(content=text))]


class FakeChat:
    def __init__(self, text="Respuesta de prueba"):
        self._text = text

    async def create(self, *args, **kwargs):
        return FakeResponse(self._text)


class FakeClient:
    def __init__(self, text="Respuesta de prueba"):
        self.chat = types.SimpleNamespace(completions=FakeChat(text))


@pytest.fixture()
def fake_model_client(monkeypatch):
    import nim_client

    def _get(name=None):
        return FakeClient("Sección de prueba generada por stub.")

    monkeypatch.setattr('nim_client.get_async_client', lambda *a, **k: _get())
    return _get
