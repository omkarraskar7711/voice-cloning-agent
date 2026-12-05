"""
CallLog ORM model – stores every call attempt and its outcome.
"""

import enum
from datetime import datetime, timezone
from sqlalchemy import String, Text, Integer, Float, DateTime, ForeignKey, Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database import Base


class CallStatus(str, enum.Enum):
    queued = "queued"
    in_progress = "in_progress"
    completed = "completed"
    failed = "failed"
    no_answer = "no_answer"
    busy = "busy"
    cancelled = "cancelled"


class CallOutcome(str, enum.Enum):
    interested = "interested"
    not_interested = "not_interested"
    callback_requested = "callback_requested"
    voicemail = "voicemail"
    invalid_number = "invalid_number"
    pending = "pending"


class SentimentLabel(str, enum.Enum):
    positive = "positive"
    neutral = "neutral"
    negative = "negative"
    unknown = "unknown"


class CallLog(Base):
    __tablename__ = "call_logs"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    # Foreign keys
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id", ondelete="CASCADE"), nullable=False, index=True)
    campaign_id: Mapped[int] = mapped_column(ForeignKey("campaigns.id", ondelete="CASCADE"), nullable=False, index=True)

    # Call metadata
    call_status: Mapped[CallStatus] = mapped_column(SAEnum(CallStatus), default=CallStatus.queued, nullable=False)
    call_duration_seconds: Mapped[float | None] = mapped_column(Float, nullable=True)
    retry_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # Content from AI engine (Omkar)
    transcript: Mapped[str | None] = mapped_column(Text, nullable=True)
    intent: Mapped[str | None] = mapped_column(String(255), nullable=True)
    sentiment: Mapped[SentimentLabel] = mapped_column(
        SAEnum(SentimentLabel), default=SentimentLabel.unknown, nullable=False
    )

    # Outcome
    final_outcome: Mapped[CallOutcome] = mapped_column(SAEnum(CallOutcome), default=CallOutcome.pending, nullable=False)
    outcome_notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Voice engine call reference (Sameer)
    external_call_id: Mapped[str | None] = mapped_column(String(255), nullable=True)

    # Timestamps
    scheduled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )

    # Relationships
    customer: Mapped["Customer"] = relationship("Customer", back_populates="call_logs")  # noqa: F821
    campaign: Mapped["Campaign"] = relationship("Campaign", back_populates="call_logs")  # noqa: F821

    def __repr__(self) -> str:
        return f"<CallLog id={self.id} customer={self.customer_id} status={self.call_status}>"
