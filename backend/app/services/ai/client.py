import json
import logging
import time
from functools import lru_cache

from openai import (
    APIConnectionError,
    AuthenticationError,
    OpenAI,
    OpenAIError,
    RateLimitError,
)

from app.core.config import settings
from app.core.errors import AIResponseError, AIUnavailableError

logger = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def get_client() -> OpenAI:
    """Return one shared OpenAI client."""
    if not settings.openai_api_key:
        raise AIUnavailableError("OpenAI API key is not configured.")

    return OpenAI(
        api_key=settings.openai_api_key,
        timeout=settings.openai_timeout_seconds,
        max_retries=settings.openai_max_retries,
    )


def chat_json(system: str, user: str) -> dict:
    """Send one chat request and return the reply parsed as a JSON object.

    This is the only place that talks to the provider. Every provider problem
    leaves here as AIUnavailableError or AIResponseError.
    """
    started = time.perf_counter()

    try:
        client = get_client()
        response = client.chat.completions.create(
            model=settings.openai_model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            response_format={"type": "json_object"},
        )

        content = response.choices[0].message.content if response.choices else None
        if not content:
            raise AIResponseError("OpenAI returned an empty response.")

        data = json.loads(content)

    except (AuthenticationError, RateLimitError) as exc:
        _log_failure(started, exc)
        raise AIUnavailableError(
            "OpenAI authentication or rate limit error."
        ) from exc
    except APIConnectionError as exc:  # timeouts are a subclass of this
        _log_failure(started, exc)
        raise AIUnavailableError("Unable to connect to OpenAI.") from exc
    except OpenAIError as exc:
        _log_failure(started, exc)
        raise AIUnavailableError("OpenAI service error.") from exc
    except json.JSONDecodeError as exc:
        _log_failure(started, exc)
        raise AIResponseError("OpenAI returned invalid JSON.") from exc

    if not isinstance(data, dict):
        raise AIResponseError("OpenAI returned JSON that is not an object.")

    usage = getattr(response, "usage", None)
    logger.info(
        "AI call ok model=%s ms=%.0f prompt_tokens=%s completion_tokens=%s",
        settings.openai_model,
        (time.perf_counter() - started) * 1000,
        getattr(usage, "prompt_tokens", None),
        getattr(usage, "completion_tokens", None),
    )
    return data


def _log_failure(started: float, exc: Exception) -> None:
    # Log the exception type only: provider messages can echo request details.
    logger.warning(
        "AI call failed ms=%.0f error=%s",
        (time.perf_counter() - started) * 1000,
        type(exc).__name__,
    )
