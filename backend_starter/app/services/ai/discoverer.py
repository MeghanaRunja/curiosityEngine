
import json

from app.services.ai.client import chat_json
from app.core.config import settings


def discover_topics(topic: str, count: int = 5):
    client = chat_json()
    response = client.chat.completions.create(
        model=settings.openai_model,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are the Discoverer of Curiosity Engine. "
                    "Generate fascinating, accurate and diverse "
                    "topics for exploration. Return JSON only."
                )
            },
            {
                "role": "user",
                "content": (
                    f"Generate {count} interesting discoveries "
                    f"related to: {topic}. "
                    "Return a JSON array. Each item must contain "
                    "title, content, category and discovery_type."
                )
            }
        ],
        response_format={"type": "json_object"}
    )

    result = response.choices[0].message.content

    return json.loads(result)
