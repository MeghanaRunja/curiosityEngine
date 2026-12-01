
import uuid

from sqlalchemy.orm import Session

from app.models.discovery import Discovery
from app.models.connection import Connection
from app.services.ai.connector import connect_topics


def create_connection(
    db: Session,
    discovery_a: Discovery,
    discovery_b: Discovery,
    title: str,
    explanation: str
):
    if discovery_a.id == discovery_b.id:
        raise ValueError("Cannot connect a discovery to itself")

    connection = Connection(
        id=str(uuid.uuid4()),
        discovery_a_id=discovery_a.id,
        discovery_b_id=discovery_b.id,
        title=title,
        explanation=explanation
    )

    db.add(connection)
    db.commit()
    db.refresh(connection)

    return connection


def get_connection(db: Session, connection_id: str):
    return db.get(Connection, connection_id)


def list_connections(db: Session):
    return db.query(Connection).order_by(
        Connection.created_at.desc()
    ).all()


def generate_connections(
    db: Session,
    discovery_ids: list[str]
):
    discoveries = (
        db.query(Discovery)
        .filter(Discovery.id.in_(discovery_ids))
        .all()
    )

    if len(discoveries) != len(set(discovery_ids)):
        raise ValueError("One or more discoveries were not found")

    connections = []

    for index, discovery_a in enumerate(discoveries):
        for discovery_b in discoveries[index + 1:]:
            # Temporary placeholder logic.
            # Phase 6 will replace this with AI.
            result = connect_topics(
                discovery_a.title,
                discovery_a.content,
                discovery_b.title,
                discovery_b.content
            )

            connection = Connection(
                id=str(uuid.uuid4()),
                discovery_a_id=discovery_a.id,
                discovery_b_id=discovery_b.id,
                title=result["title"],
                explanation=result["explanation"]
            )

            connections.append(connection)

    return connections
