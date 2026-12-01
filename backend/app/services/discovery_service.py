import logging

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.core.errors import NotFoundError
from app.models.discovery import Discovery
from app.models.enums import DiscoveryType
from app.models.exploration import Exploration
from app.services.ai.discoverer import discover_topics
from app.services.ai.explorer import explore_topic

logger = logging.getLogger(__name__)


def _discovery_from_ai(item, **links) -> Discovery:
    return Discovery(
        title=item.title,
        content=item.content,
        category=item.category or "general",
        discovery_type=DiscoveryType(item.discovery_type),
        **links,
    )


def generate_discoveries(
    db: Session, seed: str | None = None, count: int = 5
) -> list[Discovery]:
    """Create a batch of unopened discoveries (no parent, no exploration)."""
    # The AI call comes first: if it fails, nothing has been written.
    items = discover_topics(seed=seed, count=count)

    discoveries = [_discovery_from_ai(item) for item in items]
    db.add_all(discoveries)
    db.commit()

    for discovery in discoveries:
        db.refresh(discovery)

    return discoveries


def list_unopened(db: Session, limit: int) -> list[Discovery]:
    """Discoveries on the Explore page: not opened, and not part of any path."""
    statement = (
        select(Discovery)
        .where(Discovery.exploration_id.is_(None), Discovery.parent_id.is_(None))
        .order_by(Discovery.created_at.desc())
        .limit(limit)
    )
    return list(db.scalars(statement))


def get_discovery(db: Session, discovery_id: str) -> Discovery:
    discovery = db.get(Discovery, discovery_id)
    if discovery is None:
        raise NotFoundError("Discovery not found")
    return discovery


def create_branches(db: Session, parent: Discovery, count: int) -> list[Discovery]:
    """Add related child discoveries under `parent`.

    Calling this twice on the same parent adds a second set of children.
    """
    # The AI call comes first: a failure leaves the database untouched.
    items = explore_topic(title=parent.title, content=parent.content, count=count)

    # The first branch from an Explore card is what starts an exploration.
    exploration = parent.exploration
    if exploration is None:
        exploration = Exploration(title=parent.title)
        parent.exploration = exploration

    branches = [
        _discovery_from_ai(item, parent_id=parent.id, exploration=exploration)
        for item in items
    ]
    db.add_all(branches)

    # Adding children doesn't update the exploration row, so set it ourselves.
    exploration.updated_at = func.now()

    db.commit()
    for branch in branches:
        db.refresh(branch)

    return branches


def get_exploration(db: Session, exploration_id: str) -> Exploration:
    statement = (
        select(Exploration)
        .where(Exploration.id == exploration_id)
        .options(selectinload(Exploration.discoveries))
    )
    exploration = db.scalars(statement).first()
    if exploration is None:
        raise NotFoundError("Exploration not found")
    return exploration
