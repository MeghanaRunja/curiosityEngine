import uuid
from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.models.connection import Connection
from app.models.discovery import Discovery


class SavedItem(Base):
    __tablename__ = "saved_items"

    id: Mapped[str] = mapped_column(
        String, primary_key=True, default=lambda: str(uuid.uuid4())
    )

    item_type: Mapped[str] = mapped_column(String, nullable=False)

    discovery_id: Mapped[str | None] = mapped_column(
        ForeignKey("discoveries.id", ondelete="CASCADE"), nullable=True
    )
    connection_id: Mapped[str | None] = mapped_column(
        ForeignKey("connections.id", ondelete="CASCADE"), nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )

    discovery: Mapped[Discovery | None] = relationship(
        foreign_keys=[discovery_id]
    )
    connection: Mapped[Connection | None] = relationship(
        foreign_keys=[connection_id]
    )

    __table_args__ = (
        UniqueConstraint("discovery_id", name="uq_saved_items_discovery_id"),
        UniqueConstraint("connection_id", name="uq_saved_items_connection_id"),
        CheckConstraint(
            "(discovery_id IS NOT NULL AND connection_id IS NULL) "
            "OR (discovery_id IS NULL AND connection_id IS NOT NULL)",
            name="ck_saved_items_exactly_one_target",
        ),
    )
