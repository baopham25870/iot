from sqlalchemy import String, DateTime, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime

from core.database import Base
from core.enums import AssetCategory, AssetModel, AssetStatus


class Asset(Base):
    __tablename__ = "assets"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"), nullable=False
    )
    location_id: Mapped[int | None] = mapped_column(
        ForeignKey("locations.id")
    )

    asset_category: Mapped[AssetCategory]
    asset_model: Mapped[AssetModel]

    asset_code: Mapped[str] = mapped_column(String(100), nullable=False)
    asset_name: Mapped[str | None] = mapped_column(String(150))

    rtsp_link: Mapped[str | None] = mapped_column(Text)
    img_link: Mapped[str | None] = mapped_column(Text)
    last_seen: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    status: Mapped[AssetStatus] = mapped_column(default=AssetStatus.active)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
    deleted_at: Mapped[datetime | None]

    project = relationship("Project", back_populates="assets")
    location = relationship("Location", back_populates="assets")

    network_config = relationship(
        "AssetNetworkConfig", back_populates="asset", uselist=False
    )

    parents = relationship(
        "AssetLink",
        foreign_keys="AssetLink.child_asset_id",
        back_populates="child",
    )
    children = relationship(
        "AssetLink",
        foreign_keys="AssetLink.parent_asset_id",
        back_populates="parent",
    )