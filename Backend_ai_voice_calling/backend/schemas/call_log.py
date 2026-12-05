"""
Pydantic schemas for CallLog endpoints.

CallLogUpdateFromEngine is the contract for the AI engine to push
transcript / intent / sentiment back to us.
"""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, ConfigDict
from models.call_log import CallStatus, CallOutcome, SentimentLabel


class CallLogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    customer_id: int
    campaign_id: int
    call_status: CallStatus
    call_duration_seconds: Optional[float]
    retry_count: int
    transcript: Optional[str]
    intent: Optional[str]
    sentiment: SentimentLabel
    final_outcome: CallOutcome
    outcome_notes: Optional[str]
    external_call_id: Optional[str]
    scheduled_at: Optional[datetime]
    started_at: Optional[datetime]
    ended_at: Optional[datetime]
    created_at: datetime


class CallLogListOut(BaseModel):
    total: int
    items: List[CallLogOut]


# ── Integration contract with Omkar's AI Engine ───────────────────────────────

class CallLogUpdateFromEngine(BaseModel):
    """
    Payload sent by the AI engine after analysing a completed call.

    POST /calls/{id}/ai-result
    """
    transcript: Optional[str] = None
    intent: Optional[str] = None
    sentiment: Optional[SentimentLabel] = None
    final_outcome: Optional[CallOutcome] = None
    outcome_notes: Optional[str] = None


class VoiceEngineCallbackPayload(BaseModel):
    """
    Webhook payload the voice engine sends when a call ends.

    POST /calls/voice-callback
    """
    external_call_id: str
    call_status: CallStatus
    call_duration_seconds: Optional[float] = None
    started_at: Optional[datetime] = None
    ended_at: Optional[datetime] = None
    raw_transcript: Optional[str] = None
