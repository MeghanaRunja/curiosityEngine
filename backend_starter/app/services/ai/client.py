
import json
from functools import lru_cache

from openai import (
    OpenAI,
    AuthenticationError,
    RateLimitError,
    APIConnectionError,
    OpenAIError,
)

from app.core.config import settings
from app.core.errors import AIUnavailableError, AIResponseError


@lru_cache(maxsize=1)
def get_client() -> OpenAI:
    """Return a cached OpenAI client."""
    if not settings.openai_api_key:
        raise AIUnavailableError("OpenAI API key is not configured.")

    return OpenAI(
        api_key=settings.openai_api_key,
        timeout=settings.openai_timeout,
        max_retries=settings.openai_max_retries,
    )


def chat_json(system: str, user: str) -> dict:
    """Send a chat completion request and parse its JSON response."""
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

        content = response.choices[0].message.content

        if not content:
            raise AIResponseError("OpenAI returned an empty response.")

        return json.loads(content)

    except (AuthenticationError, RateLimitError) as exc:
        raise AIUnavailableError(
            "OpenAI authentication or rate limit error."
        ) from exc

    except APIConnectionError as exc:
        raise AIUnavailableError(
            "Unable to connect to OpenAI."
        ) from exc

    except OpenAIError as exc:
        raise AIUnavailableError(
            "OpenAI service error."
        ) from exc

    except json.JSONDecodeError as exc:
        raise AIResponseError(
            "OpenAI returned invalid JSON."
        ) from exc
