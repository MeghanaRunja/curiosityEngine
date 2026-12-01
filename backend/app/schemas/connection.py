from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ConnectionResponse(BaseModel):
    id: str
    discovery_a_id: str
    discovery_b_id: str
    discovery_a_title: str
    discovery_b_title: str
    title: str
    explanation: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ConnectionGenerateRequest(BaseModel):
    # 6 discoveries is at most 15 pairs, and every new pair is a paid AI call.
    discovery_ids: list[str] = Field(min_length=2, max_length=6)

    @field_validator("discovery_ids")
    @classmethod
    def ids_must_be_unique(cls, ids: list[str]) -> list[str]:
        if len(set(ids)) != len(ids):
            raise ValueError("discovery_ids must not contain duplicates")
        return ids
