from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.schemas.discovery import DiscoveryResponse
from app.services import discovery_service

router = APIRouter(prefix="/api/v1/explore", tags=["Explore"])


@router.get("", response_model=list[DiscoveryResponse])
def get_explore(
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """List unopened discoveries. Reading never generates anything."""
    return discovery_service.list_unopened(db, limit)


@router.post("/refresh", response_model=list[DiscoveryResponse], status_code=201)
def refresh_explore(
    count: int = Query(default=5, ge=1, le=10),
    db: Session = Depends(get_db),
):
    """Generate a new batch of discoveries with the AI."""
    return discovery_service.generate_discoveries(db, count=count)
