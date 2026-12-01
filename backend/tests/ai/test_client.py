"""chat_json: provider failures become our errors, and nothing else leaks out."""
import logging

import httpx
import openai
import pytest

from app.core.config import settings
from app.core.errors import AIResponseError, AIUnavailableError
from app.services.ai import client as client_module
from app.services.ai.client import chat_json

REQUEST = httpx.Request("POST", "https://api.openai.com/v1/chat/completions")


def status_error(error_class, status):
    response = httpx.Response(status, request=REQUEST)
    return error_class("provider said no", response=response, body=None)


def test_a_good_reply_is_parsed(fake_openai):
    fake_openai.queue('{"ok": true}')

    assert chat_json("system", "user") == {"ok": True}


def test_the_messages_are_sent_in_order(fake_openai):
    fake_openai.queue("{}")

    chat_json("the system text", "the user text")

    assert fake_openai.calls[0]["messages"] == [
        {"role": "system", "content": "the system text"},
        {"role": "user", "content": "the user text"},
    ]


@pytest.mark.parametrize(
    "error",
    [
        openai.APITimeoutError(request=REQUEST),
        openai.APIConnectionError(request=REQUEST),
        status_error(openai.RateLimitError, 429),
        status_error(openai.AuthenticationError, 401),
        status_error(openai.NotFoundError, 404),
        status_error(openai.InternalServerError, 500),
    ],
    ids=["timeout", "connection", "rate limit", "bad key", "bad model", "server error"],
)
def test_provider_failures_become_ai_unavailable(fake_openai, error):
    fake_openai.queue(error)

    with pytest.raises(AIUnavailableError):
        chat_json("s", "u")


@pytest.mark.parametrize(
    "content",
    ["this is not json", "", None, "[1, 2, 3]", '"just a string"', "42"],
    ids=["not json", "empty", "no content", "array", "string", "number"],
)
def test_unusable_replies_become_ai_response_errors(fake_openai, content):
    fake_openai.queue(content)

    with pytest.raises(AIResponseError):
        chat_json("s", "u")


def test_a_reply_with_no_choices_is_an_ai_response_error(monkeypatch):
    class NoChoices:
        class chat:
            class completions:
                @staticmethod
                def create(**kwargs):
                    return type("Response", (), {"choices": [], "usage": None})()

    monkeypatch.setattr("app.services.ai.client.get_client", lambda: NoChoices)

    with pytest.raises(AIResponseError):
        chat_json("s", "u")


def test_a_missing_api_key_fails_before_any_request(monkeypatch):
    monkeypatch.setattr(settings, "openai_api_key", "")
    client_module.get_client.cache_clear()

    with pytest.raises(AIUnavailableError):
        chat_json("s", "u")


def test_the_client_is_built_with_our_timeout_and_retries(monkeypatch):
    built = {}

    class SpyOpenAI:
        def __init__(self, **kwargs):
            built.update(kwargs)

    monkeypatch.setattr(settings, "openai_api_key", "test-key")
    monkeypatch.setattr(settings, "openai_timeout_seconds", 12.5)
    monkeypatch.setattr(settings, "openai_max_retries", 4)
    monkeypatch.setattr(client_module, "OpenAI", SpyOpenAI)
    client_module.get_client.cache_clear()

    client_module.get_client()
    client_module.get_client.cache_clear()

    assert built == {"api_key": "test-key", "timeout": 12.5, "max_retries": 4}


def test_successful_calls_are_logged_with_model_and_tokens(fake_openai, caplog):
    fake_openai.queue("{}")

    with caplog.at_level(logging.INFO, logger="app.services.ai.client"):
        chat_json("s", "u")

    message = " ".join(record.getMessage() for record in caplog.records)
    assert settings.openai_model in message
    assert "prompt_tokens=11" in message
    assert "completion_tokens=22" in message


def test_failures_are_logged_without_provider_details_or_prompts(fake_openai, caplog):
    fake_openai.queue(status_error(openai.AuthenticationError, 401))

    with caplog.at_level(logging.WARNING, logger="app.services.ai.client"):
        with pytest.raises(AIUnavailableError):
            chat_json("secret system text", "private user text")

    logged = " ".join(record.getMessage() for record in caplog.records)
    assert "AuthenticationError" in logged
    assert "provider said no" not in logged
    assert "private user text" not in logged
