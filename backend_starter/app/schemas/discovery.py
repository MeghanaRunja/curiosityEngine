
from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field
from typing import Optional

from app.models.enums import DiscoveryType


class DiscoveryCreate(BaseModel):
    topic: str = Field(min_length=2, max_length=300)
    category: Optional[str] = None


class DiscoveryResponse(BaseModel):
    id: str
    title: str
    content: str
    category: Optional[str]
    discovery_type: DiscoveryType
    parent_id: Optional[str]
    exploration_id: Optional[str]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class BranchRequest(BaseModel):
    count: int = Field(default=3, ge=1, le=10)


# class DiscoveryListResponse(BaseModel):
#     discoveries: list[DiscoveryResponse]
