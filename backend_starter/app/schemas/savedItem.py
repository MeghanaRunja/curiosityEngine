
from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class SavedItemCreate(BaseModel):
    item_type: str
    discovery_id: Optional[str] = None
    connection_id: Optional[str] = None


class SavedItemResponse(BaseModel):
    id: str
    item_type: str
    discovery_id: Optional[str]
    connection_id: Optional[str]
    created_at: datetime
