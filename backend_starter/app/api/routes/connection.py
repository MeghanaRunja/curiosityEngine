
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.schemas.connections import (
    ConnectionResponse,
    ConnectionGenerateRequest
)
from app.models.connection import Connection
from app.services import connectionService
from app.models.discovery import Discovery



router = APIRouter(
    prefix="/api/v1/connections",
    tags=["Connections"]
)
#Add this endpoint
@router.post("/{connection_id}/explore")
def explore_connection(
    connection_id: str,
    db: Session = Depends(get_db)
):
    connection = db.get(Connection, connection_id)

    if not connection:
        raise HTTPException(
            status_code=404,
            detail="Connection not found"
        )

    discovery_a = db.get(
        Discovery,
        connection.discovery_a_id
    )

    discovery_b = db.get(
        Discovery,
        connection.discovery_b_id
    )

    return {
        "connection_id": connection.id,
        "title": connection.title,
        "discovery_a": discovery_a.title,
        "discovery_b": discovery_b.title,
        "suggested_topic": (
            f"Explore the relationship between "
            f"{discovery_a.title} and {discovery_b.title}"
        )
    }

@router.get("", response_model=list[ConnectionResponse])
def list_connections(
    db: Session = Depends(get_db)
):
    return connectionService.list_connections(db)


@router.get("/{connection_id}", response_model=ConnectionResponse)
def retrieve_connection(
    connection_id: str,
    db: Session = Depends(get_db)
):
    connection = connectionService.get_connection(
        db, connection_id
    )

    if not connection:
        raise HTTPException(
            status_code=404,
            detail="Connection not found"
        )

    return connection


@router.post(
    "/generate",
    response_model=list[ConnectionResponse]
)
def generate_connections(
    request: ConnectionGenerateRequest,
    db: Session = Depends(get_db)
):
    try:
        return connectionService.generate_connections(
            db,
            request.discovery_ids
        )
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )
