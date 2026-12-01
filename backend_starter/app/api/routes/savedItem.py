
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.schemas.savedItem import (
    SavedItemCreate,
    SavedItemResponse
)
from app.services import savedService
from sqlalchemy import or_
from app.models.discovery import Discovery
from app.models.connection import Connection
from app.models.savedItem import SavedItem

router = APIRouter(
    prefix="/api/v1/saved",
    tags=["Saved Items"]
)

@router.post("", response_model=SavedItemResponse)
def create_saved_item(
    request: SavedItemCreate,
    db: Session = Depends(get_db)
):
    try:
        return savedService.save_item(
            db,
            request.item_type,
            request.discovery_id,
            request.connection_id
        )
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@router.get("", response_model=list[SavedItemResponse])
def list_saved_items(
    db: Session = Depends(get_db)
):
    return savedService.get_saved_items(db)

#Add this endpoint
@router.get("/search")
def search_saved_items(
    q: str,
    db: Session = Depends(get_db)
):
    query = f"%{q}%"

    discovery_ids = (
        db.query(Discovery.id)
        .filter(Discovery.title.ilike(query))
        .subquery()
    )

    connection_ids = (
        db.query(Connection.id)
        .filter(
            or_(
                Connection.title.ilike(query),
                Connection.explanation.ilike(query)
            )
        )
        .subquery()
    )

    return (
        db.query(SavedItem)
        .filter(
            or_(
                SavedItem.discovery_id.in_(discovery_ids),
                SavedItem.connection_id.in_(connection_ids)
            )
        )
        .all()
    )


@router.delete("/{saved_id}")
def remove_saved_item(
    saved_id: str,
    db: Session = Depends(get_db)
):
    success = savedService.delete_saved_item(
        db, saved_id
    )

    if not success:
        raise HTTPException(
            status_code=404,
            detail="Saved item not found"
        )

    return {"message": "Saved item removed"}
