"""
Callback ORM model – scheduled follow-up calls requested by customers.
"""

import enum
from datetime import datetime, timezone
from sqlalchemy import String, Text, DateTime, ForeignKey, Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database import Base


class CallbackStatus(str, enum.Enum):
    scheduled = "scheduled"
    completed = "completed"
    missed = "missed"
    cancelled = "cancelled"


class Callback(Base):
    __tablename__ = "callbacks"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    # Foreign keys
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id", ondelete="CASCADE"), nullable=False, index=True)
    campaign_id: Mapped[int] = mapped_column(ForeignKey("campaigns.id", ondelete="CASCADE"), nullable=False, index=True)

    # Related call log that triggered this callback (optional)
    call_log_id: Mapped[int | None] = mapped_column(ForeignKey("call_logs.id", ondelete="SET NULL"), nullable=True)

    scheduled_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    status: Mapped[CallbackStatus] = mapped_column(
        SAEnum(CallbackStatus), default=CallbackStatus.scheduled, nullable=False
    )
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    reason: Mapped[str | None] = mapped_column(String(500), nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # Relationships
    customer: Mapped["Customer"] = relationship("Customer", back_populates="callbacks")  # noqa: F821
    campaign: Mapped["Campaign"] = relationship("Campaign", back_populates="callbacks")  # noqa: F821

    def __repr__(self) -> str:
        return f"<Callback id={self.id} customer={self.customer_id} scheduled={self.scheduled_at}>"
