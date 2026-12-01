"""Small helpers that put rows in the test database."""
from app.models.connection import Connection
from app.models.discovery import Discovery
from app.models.enums import DiscoveryType
from app.models.exploration import Exploration


def make_discovery(db, title="A discovery", content="Some content.", **fields):
    values = {
        "category": "test",
        "discovery_type": DiscoveryType.QUESTION,
        **fields,
    }
    discovery = Discovery(title=title, content=content, **values)
    db.add(discovery)
    db.commit()
    db.refresh(discovery)
    return discovery


def make_exploration(db, title="An exploration"):
    exploration = Exploration(title=title)
    db.add(exploration)
    db.commit()
    db.refresh(exploration)
    return exploration


def make_connection(db, a, b, title="A link", explanation="Why they connect."):
    first, second = sorted((a.id, b.id))
    connection = Connection(
        discovery_a_id=first,
        discovery_b_id=second,
        title=title,
        explanation=explanation,
    )
    db.add(connection)
    db.commit()
    db.refresh(connection)
    return connection
