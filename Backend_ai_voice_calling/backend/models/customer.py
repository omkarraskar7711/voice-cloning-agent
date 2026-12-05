"""
Customer ORM model.
"""

import enum
from datetime import datetime, timezone
from sqlalchemy import String, Boolean, DateTime, Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database import Base


class ConsentStatus(str, enum.Enum):
    pending = "pending"
    given = "given"
    revoked = "revoked"


class Customer(Base):
    __tablename__ = "customers"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    phone_number: Mapped[str] = mapped_column(String(20), unique=True, nullable=False, index=True)
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    language_preference: Mapped[str] = mapped_column(String(10), default="en", nullable=False)
    consent_status: Mapped[ConsentStatus] = mapped_column(
        SAEnum(ConsentStatus), default=ConsentStatus.pending, nullable=False
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    notes: Mapped[str | None] = mapped_column(String(1000), nullable=True)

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
    call_logs: Mapped[list["CallLog"]] = relationship("CallLog", back_populates="customer", cascade="all, delete-orphan")  # noqa: F821
    callbacks: Mapped[list["Callback"]] = relationship("Callback", back_populates="customer", cascade="all, delete-orphan")  # noqa: F821

    def __repr__(self) -> str:
        return f"<Customer id={self.id} name={self.name!r} phone={self.phone_number!r}>"
