from types import SimpleNamespace

import pytest

from core import models


@pytest.fixture(autouse=True)
def reset_openrouter_model():
    token = models._openrouter_model.set(models.DEFAULT_OPENROUTER_MODEL)
    yield
    models._openrouter_model.reset(token)


def test_openrouter_client_uses_configured_model_and_api_key(monkeypatch) -> None:
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    models.configure_models(openrouter_model="openai/gpt-oss-120b")
    captured = {}

    class FakeChatOpenAI:
        def __init__(self, **kwargs):
            captured.update(kwargs)

    monkeypatch.setattr(models, "ChatOpenAI", FakeChatOpenAI)

    models.get_openrouter_llm()

    assert captured["model"] == "openai/gpt-oss-120b"
    assert captured["api_key"] == "test-key"
    assert captured["base_url"] == "https://openrouter.ai/api/v1"
    assert captured["reasoning_effort"] == "low"


def test_remote_model_invocation_sets_output_token_limit() -> None:
    captured = {}

    class FakeModel:
        def bind(self, **kwargs):
            captured.update(kwargs)
            return self

        def invoke(self, messages):
            return SimpleNamespace(content="ok")

    result = models.invoke_model(FakeModel(), "prompt", max_output_tokens=123)

    assert captured == {"max_tokens": 123}
    assert result.content == "ok"
