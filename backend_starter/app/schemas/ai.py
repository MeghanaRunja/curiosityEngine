from pydantic import BaseModel, Field, ConfigDict

from app.models.enums import DiscoveryType


class AIDiscovery(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=1, max_length=300)
    content: str = Field(min_length=1, max_length=5000)
    category: str = Field(min_length=1, max_length=100)
    discovery_type: DiscoveryType


class DiscoveryBatch(BaseModel):
    model_config = ConfigDict(extra="forbid")

    discoveries: list[AIDiscovery] = Field(
        min_length=1,
        max_length=20,
    )


class BranchBatch(BaseModel):
    model_config = ConfigDict(extra="forbid")

    branches: list[AIDiscovery] = Field(
        min_length=1,
        max_length=10,
    )


class AIConnection(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=1, max_length=300)
    explanation: str = Field(min_length=1, max_length=3000)