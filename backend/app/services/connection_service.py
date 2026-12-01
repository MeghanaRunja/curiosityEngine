import logging
from itertools import combinations

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.errors import NotFoundError
from app.models.connection import Connection
from app.models.discovery import Discovery
from app.models.enums import DiscoveryType
from app.models.exploration import Exploration
from app.services.ai.connector import connect_topics

logger = logging.getLogger(__name__)

_WITH_TITLES = (
    selectinload(Connection.discovery_a),
    selectinload(Connection.discovery_b),
)


def list_connections(db: Session) -> list[Connection]:
    statement = (
        select(Connection).options(*_WITH_TITLES).order_by(Connection.created_at.desc())
    )
    return list(db.scalars(statement))


def get_connection(db: Session, connection_id: str) -> Connection:
    statement = (
        select(Connection).where(Connection.id == connection_id).options(*_WITH_TITLES)
    )
    connection = db.scalars(statement).first()
    if connection is None:
        raise NotFoundError("Connection not found")
    return connection


def generate_connections(db: Session, discovery_ids: list[str]) -> list[Connection]:
    """Connect every pair among the given discoveries that isn't connected yet.

    Each new pair is one AI call. All calls happen before anything is saved, so
    one failure means no connections are stored (all or nothing).
    """
    ids = sorted(set(discovery_ids))

    discoveries = {
        d.id: d for d in db.scalars(select(Discovery).where(Discovery.id.in_(ids)))
    }
    if len(discoveries) != len(ids):
        raise NotFoundError("One or more discoveries were not found")

    existing_pairs = {
        (c.discovery_a_id, c.discovery_b_id)
        for c in db.scalars(
            select(Connection).where(
                Connection.discovery_a_id.in_(ids),
                Connection.discovery_b_id.in_(ids),
            )
        )
    }

    new_connections = []
    # Sorted ids mean (A, B) and (B, A) are the same pair.
    for a_id, b_id in combinations(ids, 2):
        if (a_id, b_id) in existing_pairs:
            continue

        a, b = discoveries[a_id], discoveries[b_id]
        result = connect_topics(
            title_a=a.title,
            content_a=a.content,
            title_b=b.title,
            content_b=b.content,
        )
        new_connections.append(
            Connection(
                discovery_a_id=a_id,
                discovery_b_id=b_id,
                title=result.title,
                explanation=result.explanation,
            )
        )

    if new_connections:
        db.add_all(new_connections)
        db.commit()

    statement = (
        select(Connection)
        .where(Connection.discovery_a_id.in_(ids), Connection.discovery_b_id.in_(ids))
        .options(*_WITH_TITLES)
        .order_by(Connection.created_at.desc())
    )
    return list(db.scalars(statement))


def explore_connection(db: Session, connection_id: str) -> Discovery:
    """Start a new exploration whose first discovery is the connection itself.

    Exploring the same connection twice starts two explorations.
    """
    connection = get_connection(db, connection_id)

    exploration = Exploration(title=connection.title)
    root = Discovery(
        title=connection.title,
        content=connection.explanation,
        category="connection",
        discovery_type=DiscoveryType.CONCEPT,
        exploration=exploration,
    )
    db.add_all([exploration, root])
    db.commit()
    db.refresh(root)

    return root
