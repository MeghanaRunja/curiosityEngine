
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.discovery import Discovery
from app.schemas.discovery import DiscoveryResponse

router = APIRouter(
    prefix="/api/v1/explore",
    tags=["Explore"]
)


@router.get("", response_model=list[DiscoveryResponse])
def get_explore(
    limit: int = 20,
    db: Session = Depends(get_db)
):
    limit = max(1, min(limit, 100))

    return (
        db.query(Discovery)
        .filter(Discovery.parent_id.is_(None))
        .order_by(Discovery.created_at.desc())
        .limit(limit)
        .all()
    )
