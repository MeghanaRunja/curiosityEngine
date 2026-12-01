import uuid
import datetime

from sqlalchemy import (
    ForeignKey,
    String,
    DateTime,
    Text,
    func
)

from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship
)

from app.database.base import Base
from app.models.discovery import Discovery


class Connection(Base):

    __tablename__ = "connections"

    # Primary key
    id: Mapped[str] = mapped_column(
        String,
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    # First discovery
    discovery_a_id: Mapped[str] = mapped_column(
        ForeignKey("discoveries.id"),
        nullable=False
    )

    # Second discovery
    discovery_b_id: Mapped[str] = mapped_column(
        ForeignKey("discoveries.id"),
        nullable=False
    )

    # Short relationship description
    title: Mapped[str] = mapped_column(
        String,
        nullable=False
    )

    # Detailed explanation
    explanation: Mapped[str | None] = mapped_column(
        Text,
        nullable=False
    )

    # First discovery relationship
    discovery_a: Mapped["Discovery"] = relationship(
        foreign_keys=[discovery_a_id]
    )

    # Second discovery relationship
    discovery_b: Mapped["Discovery"] = relationship(
        foreign_keys=[discovery_b_id]
    )

    # Creation timestamp
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now()
    )