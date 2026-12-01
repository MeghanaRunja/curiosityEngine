from typing import TypeVar

from pydantic import BaseModel, ValidationError

from app.core.errors import AIResponseError

T = TypeVar("T", bound=BaseModel)


def parse_ai_response(model: type[T], data: dict) -> T:
    """Validate the AI's JSON. Bad shapes become AIResponseError, not a crash later."""
    try:
        return model.model_validate(data)
    except ValidationError as exc:
        raise AIResponseError(
            "The AI returned a response in an unexpected format."
        ) from exc
