from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.schemas.discovery import BranchRequest, DiscoveryCreate, DiscoveryResponse
from app.services import discovery_service

router = APIRouter(prefix="/api/v1/discoveries", tags=["Discoveries"])


@router.post("", response_model=list[DiscoveryResponse], status_code=201)
def create_discoveries(request: DiscoveryCreate, db: Session = Depends(get_db)):
    """Generate a batch of discoveries around a topic."""
    return discovery_service.generate_discoveries(db, seed=request.topic)


@router.get("/{discovery_id}", response_model=DiscoveryResponse)
def retrieve_discovery(discovery_id: str, db: Session = Depends(get_db)):
    return discovery_service.get_discovery(db, discovery_id)


@router.post(
    "/{discovery_id}/branches",
    response_model=list[DiscoveryResponse],
    status_code=201,
)
def branch_discovery(
    discovery_id: str, request: BranchRequest, db: Session = Depends(get_db)
):
    parent = discovery_service.get_discovery(db, discovery_id)
    return discovery_service.create_branches(db, parent, request.count)
