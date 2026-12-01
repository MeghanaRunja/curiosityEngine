from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, model_validator

ItemType = Literal["discovery", "connection"]


class SavedItemCreate(BaseModel):
    item_type: ItemType
    discovery_id: Optional[str] = None
    connection_id: Optional[str] = None

    @model_validator(mode="after")
    def exactly_one_matching_target(self):
        if self.item_type == "discovery":
            if not self.discovery_id or self.connection_id:
                raise ValueError(
                    "A discovery item needs discovery_id and no connection_id"
                )
        else:
            if not self.connection_id or self.discovery_id:
                raise ValueError(
                    "A connection item needs connection_id and no discovery_id"
                )
        return self


class SavedItemResponse(BaseModel):
    id: str
    item_type: str
    discovery_id: Optional[str]
    connection_id: Optional[str]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class SavedItemDetail(BaseModel):
    """Everything the Saved page needs to draw a card."""

    id: str
    item_type: str
    discovery_id: Optional[str]
    connection_id: Optional[str]
    title: str
    summary: str
    category: Optional[str]
    saved_at: datetime
