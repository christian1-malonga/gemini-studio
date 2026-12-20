from types import SimpleNamespace

import pytest

from gemini_studio import core


class FakeModels:
    def __init__(self):
        self.calls = []

    def generate_content(self, **kwargs):
        self.calls.append(kwargs)
        return SimpleNamespace(text="answer")

    def generate_content_stream(self, **kwargs):
        self.calls.append({**kwargs, "contents": list(kwargs["contents"])})  # snapshot of what was sent
        for piece in ["Hel", "lo", None, "!"]:
            yield SimpleNamespace(text=piece)


@pytest.fixture
def client():
    return SimpleNamespace(models=FakeModels())


def test_ask_sends_question_with_system_instruction(client):
    assert core.ask(client, "  What is AI? ", model="m") == "answer"
    call = client.models.calls[0]
    assert call["contents"] == "What is AI?" and call["model"] == "m"
    assert call["config"]["system_instruction"] == core.SYSTEM_INSTRUCTION


def test_ask_rejects_empty(client):
    with pytest.raises(ValueError):
        core.ask(client, "   ")


def test_chat_streams_and_keeps_history(client):
    session = core.ChatSession()
    assert "".join(session.stream_reply(client, "hi")) == "Hello!"
    list(session.stream_reply(client, "again"))
    sent = client.models.calls[-1]["contents"]
    assert [t["role"] for t in sent] == ["user", "model", "user"]
    assert session.messages()[1] == ("assistant", "Hello!")


def test_chat_history_is_capped(client):
    session = core.ChatSession(max_turns=4)
    for i in range(5):
        list(session.stream_reply(client, f"m{i}"))
    assert len(session.turns) <= 5


def test_vision_uses_default_prompt(client):
    image = object()
    core.describe_image(client, image)
    contents = client.models.calls[0]["contents"]
    assert contents[0] is image and "Describe this image" in contents[1]


def test_missing_key(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    with pytest.raises(ValueError):
        core.make_client()
