from sqlalchemy import DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime

from core.database import Base
from core.enums import AssetRelation


class AssetLink(Base):
    __tablename__ = "asset_links"

    id: Mapped[int] = mapped_column(primary_key=True)
    parent_asset_id: Mapped[int] = mapped_column(
        ForeignKey("assets.id", ondelete="CASCADE"), nullable=False
    )
    child_asset_id: Mapped[int] = mapped_column(
        ForeignKey("assets.id", ondelete="CASCADE"), nullable=False
    )
    relation_type: Mapped[AssetRelation]
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)

    parent = relationship(
        "Asset", foreign_keys=[parent_asset_id], back_populates="children"
    )
    child = relationship(
        "Asset", foreign_keys=[child_asset_id], back_populates="parents"
    )