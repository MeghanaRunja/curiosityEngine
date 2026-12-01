from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.schemas.discovery import DiscoveryResponse


class ExplorationResponse(BaseModel):
    id: str
    title: str
    created_at: datetime
    updated_at: datetime
    # A flat list. Each item's parent_id lets the frontend rebuild the tree.
    discoveries: list[DiscoveryResponse]

    model_config = ConfigDict(from_attributes=True)
