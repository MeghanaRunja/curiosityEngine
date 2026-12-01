from fastapi import APIRouter, Depends
from app.core.config import settings
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.database.database import get_db

router = APIRouter()
@router.get("/health")
def readHealth(db: Session = Depends(get_db)):

    #check connection
    db.execute(text("SELECT 1"))
    
    return {
        "status": "healthy",
        "application": settings.app_name,
        "database": "connected"
        }