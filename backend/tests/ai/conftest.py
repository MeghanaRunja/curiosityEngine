import pytest

from tests.ai.fakes import FakeOpenAI


@pytest.fixture
def fake_openai(monkeypatch):
    """Replace the OpenAI client. The real AI functions run on top of it."""
    fake = FakeOpenAI()
    monkeypatch.setattr("app.services.ai.client.get_client", lambda: fake)
    return fake


def item(title="A title", discovery_type="question", **overrides):
    """One well-formed AI discovery, as the model would return it."""
    return {
        "title": title,
        "content": "Two sentences of content. Here is the second.",
        "category": "science",
        "discovery_type": discovery_type,
        **overrides,
    }
