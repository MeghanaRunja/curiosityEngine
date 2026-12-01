
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.schemas.discovery import (
    DiscoveryCreate,
    DiscoveryResponse,
    BranchRequest
)
from app.services import discoveryService

router = APIRouter(
    prefix="/api/v1/discoveries",
    tags=["Discoveries"]
)


@router.post("", response_model=DiscoveryResponse)
def create_discovery(
    request: DiscoveryCreate,
    db: Session = Depends(get_db)
):
    exploration, discovery = (
        discoveryService.create_exploration(
            db,
            request.topic,
            request.category
        )
    )

    return discovery


@router.get("/{discovery_id}", response_model=DiscoveryResponse)
def retrieve_discovery(
    discovery_id: str,
    db: Session = Depends(get_db)
):
    discovery = discoveryService.get_discovery(
        db, discovery_id
    )

    if not discovery:
        raise HTTPException(
            status_code=404,
            detail="Discovery not found"
        )

    return discovery


@router.post(
    "/{discovery_id}/branches",
    response_model=list[DiscoveryResponse]
)
def branch_discovery(
    discovery_id: str,
    request: BranchRequest,
    db: Session = Depends(get_db)
):
    parent = discoveryService.get_discovery(
        db, discovery_id
    )

    if not parent:
        raise HTTPException(
            status_code=404,
            detail="Discovery not found"
        )

    return discoveryService.create_branches(
        db,
        parent,
        request.count
    )
