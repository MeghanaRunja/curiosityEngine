
import json

from app.services.ai.client import chat_json
from app.core.config import settings

def explore_topic(title: str, content: str, count: int = 5):
    client = chat_json
    response = client.chat.completions.create(
        model=settings.openai_model,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are the Explorer of Curiosity Engine. "
                    "Expand topics into meaningful, surprising "
                    "and educational branches. Return JSON only."
                )
            },
            {
                "role": "user",
                "content": (
                    f"Explore this topic: {title}\n"
                    f"Context: {content}\n"
                    f"Generate {count} branches. "
                    "Return a JSON object with a branches array. "
                    "Each branch must have title, content, "
                    "category and discovery_type."
                )
            }
        ],
        response_format={"type": "json_object"}
    )

    return json.loads(
        response.choices[0].message.content
    )
