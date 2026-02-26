from sqlalchemy import String, Text, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime

from core.database import Base
from core.enums import WarrantyStatus


class WarrantyCase(Base):
    __tablename__ = "warranty_cases"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"), nullable=False
    )
    asset_id: Mapped[int] = mapped_column(
        ForeignKey("assets.id", ondelete="CASCADE"), nullable=False
    )

    case_code: Mapped[str | None] = mapped_column(String(50), unique=True)
    issue_title: Mapped[str] = mapped_column(String(150), nullable=False)
    issue_description: Mapped[str | None] = mapped_column(Text)

    status: Mapped[WarrantyStatus] = mapped_column(default=WarrantyStatus.open)

    opened_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
    closed_at: Mapped[datetime | None]
    created_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
    deleted_at: Mapped[datetime | None]

    asset = relationship("Asset")
    logs = relationship("WarrantyCaseLog", back_populates="case")