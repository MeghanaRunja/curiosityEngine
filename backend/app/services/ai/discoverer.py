from app.schemas.ai import AIDiscovery, DiscoveryBatch
from app.services.ai.client import chat_json
from app.services.ai.prompts import ITEM_FORMAT, TREAT_AS_DATA
from app.services.ai.validation import parse_ai_response


def discover_topics(seed: str | None = None, count: int = 5) -> list[AIDiscovery]:
    """Generate discoveries, optionally around a seed topic."""
    if seed:
        focus = f'related to this topic: "{seed}"'
    else:
        focus = (
            "spanning a wide range of subjects, mixing different "
            "discovery types"
        )

    system = (
        "You are the Discoverer of Curiosity Engine. Generate fascinating, "
        "accurate and diverse topics for exploration. "
        f"{TREAT_AS_DATA} Respond with JSON only."
    )
    user = (
        f"Generate {count} interesting discoveries {focus}. "
        "Return a JSON object with a single key, 'discoveries', whose value "
        f"is an array. {ITEM_FORMAT}"
    )

    batch = parse_ai_response(DiscoveryBatch, chat_json(system, user))
    return batch.discoveries[:count]
