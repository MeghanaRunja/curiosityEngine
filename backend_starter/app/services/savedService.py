
import uuid

from sqlalchemy.orm import Session

from app.models.savedItem import SavedItem
from app.models.discovery import Discovery
from app.models.connection import Connection


def save_item(
    db: Session,
    item_type: str,
    discovery_id: str | None = None,
    connection_id: str | None = None
):
    if item_type not in ("discovery", "connection"):
        raise ValueError("Invalid item type")

    if item_type == "discovery":
        if not discovery_id or connection_id:
            raise ValueError("Provide exactly one discovery ID")

        if not db.get(Discovery, discovery_id):
            raise ValueError("Discovery not found")

    else:
        if not connection_id or discovery_id:
            raise ValueError("Provide exactly one connection ID")

        if not db.get(Connection, connection_id):
            raise ValueError("Connection not found")

    saved = SavedItem(
        id=str(uuid.uuid4()),
        item_type=item_type,
        discovery_id=discovery_id,
        connection_id=connection_id
    )

    db.add(saved)
    db.commit()
    db.refresh(saved)

    return saved


def get_saved_items(db: Session):
    return db.query(SavedItem).order_by(
        SavedItem.created_at.desc()
    ).all()


def delete_saved_item(db: Session, saved_id: str):
    saved = db.get(SavedItem, saved_id)

    if not saved:
        return False

    db.delete(saved)
    db.commit()

    return True
