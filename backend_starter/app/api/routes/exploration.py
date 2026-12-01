
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.exploration import Exploration
from app.models.discovery import Discovery
from app.schemas.discovery import DiscoveryResponse

router = APIRouter(
    prefix="/api/v1/explorations",
    tags=["Explorations"]
)


@router.get("/{exploration_id}")
def get_exploration(
    exploration_id: str,
    db: Session = Depends(get_db)
):
    exploration = db.get(Exploration, exploration_id)

    if not exploration:
        raise HTTPException(
            status_code=404,
            detail="Exploration not found"
        )

    discoveries = (
        db.query(Discovery)
        .filter(
            Discovery.exploration_id == exploration_id
        )
        .order_by(Discovery.created_at)
        .all()
    )

    return {
        "id": exploration.id,
        "title": exploration.title,
        "discoveries": [
            DiscoveryResponse.model_validate(item)
            for item in discoveries
        ]
    }
