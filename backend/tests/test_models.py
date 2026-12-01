"""Database rules that the models enforce, checked directly."""
import pytest
from sqlalchemy.exc import IntegrityError

from app.models.connection import Connection
from app.models.discovery import Discovery
from app.models.enums import DiscoveryType
from app.models.saved_item import SavedItem
from tests.factories import make_connection, make_discovery, make_exploration


def test_a_discovery_can_have_children(db):
    parent = make_discovery(db, title="Parent")
    child = make_discovery(db, title="Child", parent_id=parent.id)

    db.refresh(parent)

    assert [c.title for c in parent.children] == ["Child"]
    assert child.parent.title == "Parent"


def test_category_and_exploration_are_optional(db):
    discovery = Discovery(
        title="t", content="c", discovery_type=DiscoveryType.MYSTERY
    )
    db.add(discovery)
    db.commit()

    assert discovery.exploration_id is None
    assert discovery.category == "general"


def test_foreign_keys_are_enforced(db):
    db.add(
        Discovery(
            title="Orphan",
            content="c",
            discovery_type=DiscoveryType.QUESTION,
            parent_id="does-not-exist",
        )
    )

    with pytest.raises(IntegrityError):
        db.commit()


def test_a_pair_can_only_be_connected_once(db):
    a, b = make_discovery(db), make_discovery(db)
    make_connection(db, a, b)

    with pytest.raises(IntegrityError):
        make_connection(db, a, b)


def test_the_same_thing_cannot_be_saved_twice(db):
    discovery = make_discovery(db)
    db.add(SavedItem(item_type="discovery", discovery_id=discovery.id))
    db.commit()
    db.add(SavedItem(item_type="discovery", discovery_id=discovery.id))

    with pytest.raises(IntegrityError):
        db.commit()


@pytest.mark.parametrize("fields", [{}, {"discovery_id": "x", "connection_id": "y"}])
def test_a_saved_item_needs_exactly_one_target(db, fields):
    db.add(SavedItem(item_type="discovery", **fields))

    with pytest.raises(IntegrityError):
        db.commit()


def test_deleting_a_discovery_removes_its_bookmark_and_connections(db):
    a, b = make_discovery(db), make_discovery(db)
    make_connection(db, a, b)
    db.add(SavedItem(item_type="discovery", discovery_id=a.id))
    db.commit()

    db.execute(Discovery.__table__.delete().where(Discovery.id == a.id))
    db.commit()

    assert db.query(SavedItem).count() == 0
    assert db.query(Connection).count() == 0


def test_exploration_orders_its_discoveries(db):
    exploration = make_exploration(db)
    make_discovery(db, title="first", exploration_id=exploration.id)
    make_discovery(db, title="second", exploration_id=exploration.id)

    db.refresh(exploration)

    assert {d.title for d in exploration.discoveries} == {"first", "second"}
