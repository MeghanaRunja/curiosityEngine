
from __future__ import annotations

import uuid

from datetime import datetime

from sqlalchemy import (
    DateTime,
    String,
    func
)

from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship
)

from app.database.base import Base
#from models.discovery import Discovery


class Exploration(Base):

    __tablename__ = "explorations"

    # Primary key
    id: Mapped[str] = mapped_column(
        String,
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    # Exploration title
    title: Mapped[str] = mapped_column(
        String,
        nullable=False
    )

    # Creation timestamp
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now()
    )

    # Updated timestamp
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    # Discoveries belonging to this exploration
    discoveries: Mapped[list["Discovery"]] = relationship(
        "Discovery",
        back_populates="exploration"
    )
