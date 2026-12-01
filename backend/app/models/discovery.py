import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Enum as SQLAlchemyEnum

from app.database.base import Base
from app.models.enums import DiscoveryType


class Discovery(Base):
    __tablename__ = "discoveries"

    id: Mapped[str] = mapped_column(
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )

    title: Mapped[str] = mapped_column(String(300), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[str | None] = mapped_column(
        String(100), nullable=True, default="general"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )

    discovery_type: Mapped[DiscoveryType] = mapped_column(
        SQLAlchemyEnum(DiscoveryType), nullable=False
    )

    # The previous step in an exploration. None for a root discovery.
    parent_id: Mapped[str | None] = mapped_column(
        ForeignKey("discoveries.id"), nullable=True
    )

    # None until the user opens the discovery (the first branch creates it).
    exploration_id: Mapped[str | None] = mapped_column(
        ForeignKey("explorations.id"), nullable=True
    )

    children: Mapped[list["Discovery"]] = relationship(back_populates="parent")

    parent: Mapped["Discovery | None"] = relationship(
        back_populates="children", remote_side=[id]
    )

    exploration: Mapped["Exploration | None"] = relationship(
        "Exploration", back_populates="discoveries"
    )
