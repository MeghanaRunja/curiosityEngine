import uuid
from datetime import datetime

from sqlalchemy import (
    DateTime,
    ForeignKey,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.models.discovery import Discovery


class Connection(Base):
    __tablename__ = "connections"

    # A pair is stored once, with the smaller id first (see connection_service).
    __table_args__ = (
        UniqueConstraint(
            "discovery_a_id", "discovery_b_id", name="uq_connections_pair"
        ),
    )

    id: Mapped[str] = mapped_column(
        String, primary_key=True, default=lambda: str(uuid.uuid4())
    )

    discovery_a_id: Mapped[str] = mapped_column(
        ForeignKey("discoveries.id", ondelete="CASCADE"), nullable=False
    )
    discovery_b_id: Mapped[str] = mapped_column(
        ForeignKey("discoveries.id", ondelete="CASCADE"), nullable=False
    )

    title: Mapped[str] = mapped_column(String(300), nullable=False)
    explanation: Mapped[str] = mapped_column(Text, nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )

    discovery_a: Mapped[Discovery] = relationship(foreign_keys=[discovery_a_id])
    discovery_b: Mapped[Discovery] = relationship(foreign_keys=[discovery_b_id])

    # Read by ConnectionResponse so a card can show "A x B" without extra requests.
    @property
    def discovery_a_title(self) -> str:
        return self.discovery_a.title

    @property
    def discovery_b_title(self) -> str:
        return self.discovery_b.title
