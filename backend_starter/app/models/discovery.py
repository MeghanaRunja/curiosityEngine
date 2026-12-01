
import uuid

from datetime import datetime

from sqlalchemy import (
    DateTime,
    Enum as SQLAlchemyEnum,
    ForeignKey,
    func,
    String,
    Text
)

from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship
)

from app.database.base import Base
from app.models.enums import DiscoveryType
#from app.models.exploration import Exploration


class Discovery(Base):

    __tablename__ = "discoveries"
    

    # Primary key
    id: Mapped[str] = mapped_column(
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    title: Mapped[str] = mapped_column(String(300), nullable=False)

    content: Mapped[str] = mapped_column(Text, nullable=False)

    category: Mapped[str | None] = mapped_column(String(100), nullable=True, default="general")

    # Creation timestamp
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now()
    )

    # Discovery type
    discovery_type: Mapped[DiscoveryType] = mapped_column(
        SQLAlchemyEnum(DiscoveryType),
        nullable=False
    )

    # Optional parent ID
    parent_id: Mapped[str | None] = mapped_column(
        ForeignKey("discoveries.id"),
        nullable=True
    )

    # Exploration foreign key
    exploration_id: Mapped[str | None] = mapped_column(
        ForeignKey("explorations.id"),
        nullable=True
    )

    # Child discoveries
    children: Mapped[list["Discovery"]] = relationship(
        back_populates="parent"
    )

    # Parent discovery
    parent: Mapped["Discovery | None"] = relationship(
        back_populates="children",
        remote_side=[id]
    )

    # Exploration relationship
    exploration: Mapped["Exploration | None"] = relationship(
        "Exploration",
        back_populates="discoveries"
    )