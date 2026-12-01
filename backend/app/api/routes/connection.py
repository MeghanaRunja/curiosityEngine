from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.schemas.connection import ConnectionGenerateRequest, ConnectionResponse
from app.schemas.discovery import DiscoveryResponse
from app.services import connection_service

router = APIRouter(prefix="/api/v1/connections", tags=["Connections"])


@router.post("/generate", response_model=list[ConnectionResponse])
def generate_connections(
    request: ConnectionGenerateRequest, db: Session = Depends(get_db)
):
    return connection_service.generate_connections(db, request.discovery_ids)


@router.get("", response_model=list[ConnectionResponse])
def list_connections(db: Session = Depends(get_db)):
    return connection_service.list_connections(db)


@router.get("/{connection_id}", response_model=ConnectionResponse)
def retrieve_connection(connection_id: str, db: Session = Depends(get_db)):
    return connection_service.get_connection(db, connection_id)


@router.post(
    "/{connection_id}/explore", response_model=DiscoveryResponse, status_code=201
)
def explore_connection(connection_id: str, db: Session = Depends(get_db)):
    """Start an exploration from a connection. Branch from the result as usual."""
    return connection_service.explore_connection(db, connection_id)
