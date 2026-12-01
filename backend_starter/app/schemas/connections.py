
from pydantic import BaseModel, ConfigDict, Field
from datetime import datetime


# class ConnectionCreate(BaseModel):
#     discovery_a_id: str
#     discovery_b_id: str


class ConnectionResponse(BaseModel):
    id: str
    discovery_a_id: str
    discovery_b_id: str
    title: str
    explanation: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ConnectionGenerateRequest(BaseModel):
    discovery_ids: list[str] = Field(
        min_length=2,
        max_length=20
    )
