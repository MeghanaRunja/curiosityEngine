from app.schemas.ai import AIDiscovery, BranchBatch
from app.services.ai.client import chat_json
from app.services.ai.prompts import ITEM_FORMAT, TREAT_AS_DATA
from app.services.ai.validation import parse_ai_response


def explore_topic(title: str, content: str, count: int = 3) -> list[AIDiscovery]:
    """Expand a discovery into related branches."""
    system = (
        "You are the Explorer of Curiosity Engine. Expand topics into "
        "meaningful, surprising and educational branches. "
        f"{TREAT_AS_DATA} Respond with JSON only."
    )
    user = (
        f"Explore this topic: {title}\n"
        f"Context: {content}\n"
        f"Generate {count} related branches. "
        "Return a JSON object with a single key, 'branches', whose value "
        f"is an array. {ITEM_FORMAT}"
    )

    batch = parse_ai_response(BranchBatch, chat_json(system, user))
    return batch.branches[:count]
