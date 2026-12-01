
import json

from app.services.ai.client import chat_json
from app.core.config import settings


def connect_topics(
    title_a: str,
    content_a: str,
    title_b: str,
    content_b: str
):
    client = chat_json()
    response = client.chat.completions.create(
        model=settings.openai_model,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are the Connector of Curiosity Engine. "
                    "Find meaningful, accurate and unexpected "
                    "relationships between ideas. Do not invent "
                    "facts. Return JSON only."
                )
            },
            {
                "role": "user",
                "content": (
                    f"Topic A: {title_a}\n{content_a}\n\n"
                    f"Topic B: {title_b}\n{content_b}\n\n"
                    "Explain their relationship. Return a JSON "
                    "object with title and explanation."
                )
            }
        ],
        response_format={"type": "json_object"}
    )

    return json.loads(
        response.choices[0].message.content
    )
