from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.core.errors import NotFoundError
from app.models.connection import Connection
from app.models.discovery import Discovery
from app.models.saved_item import SavedItem
from app.schemas.saved_item import SavedItemDetail

_WITH_TARGETS = (
    selectinload(SavedItem.discovery),
    selectinload(SavedItem.connection),
)


def save_item(
    db: Session,
    item_type: str,
    discovery_id: str | None = None,
    connection_id: str | None = None,
) -> tuple[SavedItem, bool]:
    """Save a discovery or connection. Returns (item, created).

    Saving something that is already saved returns the existing item.
    The request shape is validated by SavedItemCreate before this runs.
    """
    if item_type == "discovery":
        if db.get(Discovery, discovery_id) is None:
            raise NotFoundError("Discovery not found")
        existing_query = select(SavedItem).where(SavedItem.discovery_id == discovery_id)
    else:
        if db.get(Connection, connection_id) is None:
            raise NotFoundError("Connection not found")
        existing_query = select(SavedItem).where(
            SavedItem.connection_id == connection_id
        )

    existing = db.scalars(existing_query).first()
    if existing is not None:
        return existing, False

    saved = SavedItem(
        item_type=item_type,
        discovery_id=discovery_id,
        connection_id=connection_id,
    )
    db.add(saved)

    try:
        db.commit()
    except IntegrityError:
        # Two requests raced past the check above; the unique constraint won.
        db.rollback()
        existing = db.scalars(existing_query).first()
        if existing is not None:
            return existing, False
        raise

    db.refresh(saved)
    return saved, True


def to_detail(saved: SavedItem) -> SavedItemDetail:
    if saved.discovery is not None:
        title = saved.discovery.title
        summary = saved.discovery.content
        category = saved.discovery.category
    else:
        title = saved.connection.title
        summary = saved.connection.explanation
        category = None

    return SavedItemDetail(
        id=saved.id,
        item_type=saved.item_type,
        discovery_id=saved.discovery_id,
        connection_id=saved.connection_id,
        title=title,
        summary=summary,
        category=category,
        saved_at=saved.created_at,
    )


def list_saved(
    db: Session, item_type: str | None = None, category: str | None = None
) -> list[SavedItemDetail]:
    statement = (
        select(SavedItem)
        .outerjoin(Discovery, SavedItem.discovery_id == Discovery.id)
        .options(*_WITH_TARGETS)
        .order_by(SavedItem.created_at.desc())
    )
    if item_type:
        statement = statement.where(SavedItem.item_type == item_type)
    if category:
        statement = statement.where(Discovery.category == category)

    return [to_detail(saved) for saved in db.scalars(statement)]


def search_saved(db: Session, q: str, limit: int = 50) -> list[SavedItemDetail]:
    """Search saved items by title and content. %, _ in `q` match literally."""
    statement = (
        select(SavedItem)
        .outerjoin(Discovery, SavedItem.discovery_id == Discovery.id)
        .outerjoin(Connection, SavedItem.connection_id == Connection.id)
        .where(
            or_(
                Discovery.title.icontains(q, autoescape=True),
                Discovery.content.icontains(q, autoescape=True),
                Connection.title.icontains(q, autoescape=True),
                Connection.explanation.icontains(q, autoescape=True),
            )
        )
        .options(*_WITH_TARGETS)
        .order_by(SavedItem.created_at.desc())
        .limit(limit)
    )
    return [to_detail(saved) for saved in db.scalars(statement)]


def delete_saved_item(db: Session, saved_id: str) -> None:
    saved = db.get(SavedItem, saved_id)
    if saved is None:
        raise NotFoundError("Saved item not found")

    db.delete(saved)
    db.commit()
