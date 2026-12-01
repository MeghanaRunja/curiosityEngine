"""The shapes the AI must return. Anything else is rejected as an AIResponseError."""
from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import DiscoveryType


class _AIModel(BaseModel):
    # Harmless extra keys from the model are ignored rather than failing the request.
    model_config = ConfigDict(extra="ignore", str_strip_whitespace=True)


class AIDiscovery(_AIModel):
    title: str = Field(min_length=1, max_length=300)
    content: str = Field(min_length=1, max_length=5000)
    category: str = Field(min_length=1, max_length=100)
    discovery_type: DiscoveryType


class DiscoveryBatch(_AIModel):
    discoveries: list[AIDiscovery] = Field(min_length=1, max_length=20)


class BranchBatch(_AIModel):
    branches: list[AIDiscovery] = Field(min_length=1, max_length=10)


class AIConnection(_AIModel):
    title: str = Field(min_length=1, max_length=300)
    explanation: str = Field(min_length=1, max_length=3000)
