from typing import Optional

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.schemas.saved_item import (
    ItemType,
    SavedItemCreate,
    SavedItemDetail,
    SavedItemResponse,
)
from app.services import saved_service

router = APIRouter(prefix="/api/v1/saved", tags=["Saved Items"])


@router.post("", response_model=SavedItemResponse, status_code=201)
def create_saved_item(
    request: SavedItemCreate, response: Response, db: Session = Depends(get_db)
):
    saved, created = saved_service.save_item(
        db, request.item_type, request.discovery_id, request.connection_id
    )
    if not created:
        response.status_code = 200  # already saved: return the existing item
    return saved


@router.get("", response_model=list[SavedItemDetail])
def list_saved_items(
    item_type: Optional[ItemType] = None,
    category: Optional[str] = None,
    db: Session = Depends(get_db),
):
    return saved_service.list_saved(db, item_type, category)


# Declared before any GET /{saved_id}: routes of the same method match in order.
@router.get("/search", response_model=list[SavedItemDetail])
def search_saved_items(
    q: str = Query(min_length=1, max_length=100),
    limit: int = Query(default=50, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return saved_service.search_saved(db, q, limit)


@router.delete("/{saved_id}", status_code=204)
def remove_saved_item(saved_id: str, db: Session = Depends(get_db)):
    saved_service.delete_saved_item(db, saved_id)
    return Response(status_code=204)
