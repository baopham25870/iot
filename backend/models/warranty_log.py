from sqlalchemy import String, Text, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime

from core.database import Base


class WarrantyCaseLog(Base):
    __tablename__ = "warranty_case_logs"

    id: Mapped[int] = mapped_column(primary_key=True)
    warranty_case_id: Mapped[int] = mapped_column(
        ForeignKey("warranty_cases.id", ondelete="CASCADE"), nullable=False
    )
    action: Mapped[str] = mapped_column(String(50), nullable=False)
    note: Mapped[str | None] = mapped_column(Text)
    created_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)

    case = relationship("WarrantyCase", back_populates="logs")
    creator = relationship("User", back_populates="warranty_logs")