from app.schemas.ai import AIConnection
from app.services.ai.client import chat_json
from app.services.ai.prompts import TREAT_AS_DATA
from app.services.ai.validation import parse_ai_response


def connect_topics(
    title_a: str, content_a: str, title_b: str, content_b: str
) -> AIConnection:
    """Explain a non-obvious relationship between two topics."""
    system = (
        "You are the Connector of Curiosity Engine. Find meaningful, "
        "accurate and unexpected relationships between ideas. Explain why "
        "the relationship is interesting, not just that the topics are "
        f"similar. Do not invent facts. {TREAT_AS_DATA} Respond with JSON only."
    )
    user = (
        f"Topic A: {title_a}\n{content_a}\n\n"
        f"Topic B: {title_b}\n{content_b}\n\n"
        "Explain their relationship. Return a JSON object with exactly two "
        "keys: title (a short name for the relationship) and explanation."
    )

    return parse_ai_response(AIConnection, chat_json(system, user))
