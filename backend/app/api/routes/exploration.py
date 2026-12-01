from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.schemas.exploration import ExplorationResponse
from app.services import discovery_service

router = APIRouter(prefix="/api/v1/explorations", tags=["Explorations"])


@router.get("/{exploration_id}", response_model=ExplorationResponse)
def get_exploration(exploration_id: str, db: Session = Depends(get_db)):
    return discovery_service.get_exploration(db, exploration_id)
