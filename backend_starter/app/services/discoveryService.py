
import uuid
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.discovery import Discovery
from app.models.enums import DiscoveryType
from app.models.exploration import Exploration
from app.services.ai.explorer import explore_topic
from app.services.ai.discoverer import discover_topics

def generate_discoveries(db: Session, seed=None, count=5):
    # AI call happens before any database changes
    items = discoverer.generate(seed=seed, count=count)

    discoveries = []

    for item in items:
        discovery = Discovery(
            title=item["title"],
            content=item["content"],
            category=item.get("category", "general"),
            parent_id=None,
            exploration_id=None,
        )
        discoveries.append(discovery)

    db.add_all(discoveries)
    db.commit()

    for discovery in discoveries:
        db.refresh(discovery)

    return discoveries


def create_exploration(
    db: Session,
    topic: str,
    category: str | None = None
):
    exploration = Exploration(
        id=str(uuid.uuid4()),
        title=topic
    )

    discovery = Discovery(
        id=str(uuid.uuid4()),
        title=topic,
        content=f"An exploration of {topic}.",
        category=category,
        discovery_type=DiscoveryType.QUESTION,
        exploration=exploration
    )

    db.add(exploration)
    db.add(discovery)
    db.commit()
    db.refresh(discovery)

    return exploration, discovery


def get_discovery(db: Session, discovery_id: str):
    return db.get(Discovery, discovery_id)


def create_branches(
    db: Session,
    parent: Discovery,
    count: int
):
    generated = explore_topic(
    parent.title,
    parent.content,
    count
    )

    branches = []

    for item in generated["branches"]:
        branch = Discovery(
            id=str(uuid.uuid4()),
            title=item["title"],
            content=item["content"],
            category=item.get("category"),
            discovery_type=DiscoveryType(
                item["discovery_type"]
            ),
            parent_id=parent.id,
            exploration_id=parent.exploration_id
        )

        branches.append(branch)

    db.add_all(branches)
    db.commit()

    for branch in branches:
        db.refresh(branch)

    return branches