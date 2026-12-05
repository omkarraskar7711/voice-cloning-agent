"""
Pydantic schemas for Callback endpoints.
"""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, field_validator, ConfigDict
from models.callback import CallbackStatus


class CallbackCreate(BaseModel):
    customer_id: int
    campaign_id: int
    call_log_id: Optional[int] = None
    scheduled_at: datetime
    reason: Optional[str] = None
    notes: Optional[str] = None

    @field_validator("scheduled_at")
    @classmethod
    def must_be_future(cls, v: datetime) -> datetime:
        from datetime import timezone
        now = datetime.now(timezone.utc)
        # Make naive datetimes UTC-aware for comparison
        if v.tzinfo is None:
            from datetime import timezone as tz
            v = v.replace(tzinfo=tz.utc)
        if v <= now:
            raise ValueError("scheduled_at must be a future datetime.")
        return v


class CallbackUpdate(BaseModel):
    scheduled_at: Optional[datetime] = None
    status: Optional[CallbackStatus] = None
    notes: Optional[str] = None
    reason: Optional[str] = None


class CallbackOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    customer_id: int
    campaign_id: int
    call_log_id: Optional[int]
    scheduled_at: datetime
    status: CallbackStatus
    notes: Optional[str]
    reason: Optional[str]
    created_at: datetime
    updated_at: datetime


class CallbackListOut(BaseModel):
    total: int
    items: List[CallbackOut]
