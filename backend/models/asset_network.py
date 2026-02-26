from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import INET, ARRAY

from core.database import Base


class AssetNetworkConfig(Base):
    __tablename__ = "asset_network_configs"

    id: Mapped[int] = mapped_column(primary_key=True)

    asset_id: Mapped[int] = mapped_column(
        ForeignKey("assets.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )

    ip_address: Mapped[str] = mapped_column(INET, nullable=False)
    netmask: Mapped[str | None] = mapped_column(INET, nullable=True)
    gateway: Mapped[str | None] = mapped_column(INET, nullable=True)

    # 👇 QUAN TRỌNG: chỉ rõ ARRAY + nullable
    dns: Mapped[list[str] | None] = mapped_column(
        ARRAY(INET),
        nullable=True,
    )

    ntp: Mapped[list[str] | None] = mapped_column(
        ARRAY(Text),
        nullable=True,
    )

    username: Mapped[str | None] = mapped_column(nullable=True)
    password: Mapped[str | None] = mapped_column(nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        nullable=False,
    )

    asset = relationship(
        "Asset",
        back_populates="network_config",
        lazy="joined",
    )