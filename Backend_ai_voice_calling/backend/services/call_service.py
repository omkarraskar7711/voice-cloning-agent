"""
Business logic for call queue management and call lifecycle.

Mock calling is enabled when config.settings.mock_calls == True.
Real telephony integration points are clearly marked with
# VOICE_ENGINE_INTEGRATION comments.
"""

import uuid
import asyncio
from datetime import datetime, timezone
from typing import Optional
from sqlalchemy.orm import Session

from models.call_log import CallLog, CallStatus, CallOutcome, SentimentLabel
from models.customer import Customer, ConsentStatus
from models.campaign import Campaign, CampaignStatus
from schemas.call_log import CallLogUpdateFromEngine, VoiceEngineCallbackPayload
from config import settings


# ── Queue creation ────────────────────────────────────────────────────────────

def enqueue_campaign_calls(db: Session, campaign_id: int) -> int:
    """
    Create a CallLog(queued) entry for every active, consenting customer
    that does not already have a pending or in-progress call for this campaign.

    Returns the number of new entries created.
    """
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    if not campaign or campaign.status != CampaignStatus.active:
        raise ValueError("Campaign must be active to enqueue calls.")

    customers = (
        db.query(Customer)
        .filter(Customer.is_active == True, Customer.consent_status == ConsentStatus.given)  # noqa: E712
        .all()
    )

    created = 0
    for customer in customers:
        existing = (
            db.query(CallLog)
            .filter(
                CallLog.customer_id == customer.id,
                CallLog.campaign_id == campaign_id,
                CallLog.call_status.in_([CallStatus.queued, CallStatus.in_progress]),
            )
            .first()
        )
        if existing:
            continue

        log = CallLog(customer_id=customer.id, campaign_id=campaign_id)
        db.add(log)
        created += 1

    db.commit()
    return created


# ── Call lifecycle ─────────────────────────────────────────────────────────────

async def initiate_call(db: Session, call_log_id: int) -> CallLog:
    """
    Initiate a single call.  In mock mode, simulates the call immediately.
    In production mode this calls Sameer's voice engine.

    NEVER initiates a call if consent is not 'given'.
    """
    call_log = db.query(CallLog).filter(CallLog.id == call_log_id).first()
    if not call_log:
        raise ValueError(f"CallLog {call_log_id} not found.")

    # Consent guard – do not call without explicit consent
    customer = db.query(Customer).filter(Customer.id == call_log.customer_id).first()
    if not customer or customer.consent_status != ConsentStatus.given:
        call_log.call_status = CallStatus.cancelled
        call_log.outcome_notes = "Call cancelled: customer consent not given."
        db.commit()
        raise PermissionError("Cannot initiate call: customer has not given consent.")

    call_log.call_status = CallStatus.in_progress
    call_log.started_at = datetime.now(timezone.utc)
    call_log.external_call_id = str(uuid.uuid4())
    db.commit()

    if settings.mock_calls:
        await _mock_call(db, call_log)
    else:
        await _real_call(db, call_log, customer)  # VOICE_ENGINE_INTEGRATION

    db.refresh(call_log)
    return call_log


async def _mock_call(db: Session, call_log: CallLog) -> None:
    """Simulate a completed call with synthetic data."""
    await asyncio.sleep(0)  # yield control

    call_log.call_status = CallStatus.completed
    call_log.ended_at = datetime.now(timezone.utc)
    call_log.call_duration_seconds = 42.0
    call_log.transcript = (
        "[MOCK] Agent: Hello, I'm calling about our new product. "
        "Customer: Tell me more. Agent: [pitch]. Customer: Sounds interesting."
    )
    call_log.intent = "interested"
    call_log.sentiment = SentimentLabel.positive
    call_log.final_outcome = CallOutcome.interested
    db.commit()


async def _real_call(db: Session, call_log: CallLog, customer: Customer) -> None:
    """
    VOICE_ENGINE_INTEGRATION – placeholder for the voice engine HTTP call.

    Expected request to voice engine:
        POST {VOICE_ENGINE_BASE_URL}/calls
        Headers: Authorization: Bearer {VOICE_ENGINE_API_KEY}
        Body: {
            "external_call_id": call_log.external_call_id,
            "phone_number": customer.phone_number,
            "language": campaign.language,
            "callback_url": "{our_base_url}/calls/voice-callback"
        }

    The voice engine will POST the result back to /calls/voice-callback.
    """
    # TODO: implement once voice engine API contract is confirmed
    import httpx
    campaign = db.query(Campaign).filter(Campaign.id == call_log.campaign_id).first()
    payload = {
        "external_call_id": call_log.external_call_id,
        "phone_number": customer.phone_number,
        "language": campaign.language if campaign else "en",
        "pitch_script": campaign.pitch_script if campaign else "",
        "callback_url": f"{settings.voice_engine_base_url}/calls/voice-callback",
    }
    async with httpx.AsyncClient(timeout=settings.voice_engine_timeout) as client:
        resp = await client.post(
            f"{settings.voice_engine_base_url}/calls",
            json=payload,
            headers={"Authorization": f"Bearer {settings.voice_engine_api_key}"},
        )
        resp.raise_for_status()


# ── Voice engine webhook ───────────────────────────────────────────────────────

def handle_voice_callback(db: Session, payload: VoiceEngineCallbackPayload) -> Optional[CallLog]:
    """
    Called by the voice engine webhook (POST /calls/voice-callback).
    Updates the call log with the result from the voice engine.
    """
    call_log = (
        db.query(CallLog)
        .filter(CallLog.external_call_id == payload.external_call_id)
        .first()
    )
    if not call_log:
        return None

    call_log.call_status = payload.call_status
    call_log.call_duration_seconds = payload.call_duration_seconds
    call_log.started_at = payload.started_at or call_log.started_at
    call_log.ended_at = payload.ended_at
    if payload.raw_transcript:
        call_log.transcript = payload.raw_transcript
    db.commit()
    db.refresh(call_log)
    return call_log


# ── AI engine result ───────────────────────────────────────────────────────────

def apply_ai_result(db: Session, call_log_id: int, data: CallLogUpdateFromEngine) -> Optional[CallLog]:
    """
    AI_ENGINE_INTEGRATION – called by the AI engine after analysing a call.
    POST /calls/{id}/ai-result
    """
    call_log = db.query(CallLog).filter(CallLog.id == call_log_id).first()
    if not call_log:
        return None

    for field, value in data.model_dump(exclude_unset=True).items():
        if value is not None:
            setattr(call_log, field, value)
    db.commit()
    db.refresh(call_log)
    return call_log


# ── CRUD ───────────────────────────────────────────────────────────────────────

def get_call_log(db: Session, call_log_id: int) -> Optional[CallLog]:
    return db.query(CallLog).filter(CallLog.id == call_log_id).first()


def list_call_logs(
    db: Session,
    customer_id: Optional[int] = None,
    campaign_id: Optional[int] = None,
    call_status: Optional[CallStatus] = None,
    skip: int = 0,
    limit: int = 100,
):
    query = db.query(CallLog)
    if customer_id:
        query = query.filter(CallLog.customer_id == customer_id)
    if campaign_id:
        query = query.filter(CallLog.campaign_id == campaign_id)
    if call_status:
        query = query.filter(CallLog.call_status == call_status)

    total = query.count()
    items = query.order_by(CallLog.created_at.desc()).offset(skip).limit(limit).all()
    return total, items


# ── Retry logic ────────────────────────────────────────────────────────────────

def retry_failed_calls(db: Session, campaign_id: int) -> int:
    """
    Re-queue failed / no-answer calls that have not exceeded max retries.
    Returns the count of calls re-queued.
    """
    failed = (
        db.query(CallLog)
        .filter(
            CallLog.campaign_id == campaign_id,
            CallLog.call_status.in_([CallStatus.failed, CallStatus.no_answer]),
            CallLog.retry_count < settings.max_retry_attempts,
        )
        .all()
    )
    for call in failed:
        call.retry_count += 1
        call.call_status = CallStatus.queued
        call.started_at = None
        call.ended_at = None
    db.commit()
    return len(failed)


# ── Analytics ─────────────────────────────────────────────────────────────────

def get_analytics(db: Session, campaign_id: Optional[int] = None) -> dict:
    query = db.query(CallLog)
    if campaign_id:
        query = query.filter(CallLog.campaign_id == campaign_id)

    all_logs = query.all()
    total = len(all_logs)

    if total == 0:
        return {
            "total_calls": 0,
            "by_status": {},
            "by_outcome": {},
            "by_sentiment": {},
            "avg_duration_seconds": None,
        }

    from collections import Counter
    status_counts = Counter(log.call_status.value for log in all_logs)
    outcome_counts = Counter(log.final_outcome.value for log in all_logs)
    sentiment_counts = Counter(log.sentiment.value for log in all_logs)

    durations = [log.call_duration_seconds for log in all_logs if log.call_duration_seconds]
    avg_duration = round(sum(durations) / len(durations), 2) if durations else None

    return {
        "total_calls": total,
        "by_status": dict(status_counts),
        "by_outcome": dict(outcome_counts),
        "by_sentiment": dict(sentiment_counts),
        "avg_duration_seconds": avg_duration,
    }
