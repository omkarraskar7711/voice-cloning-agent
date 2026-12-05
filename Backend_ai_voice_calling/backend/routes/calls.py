"""
Call log routes.

Endpoints
---------
GET    /calls                       List call logs
GET    /calls/{id}                  Get single call log
POST   /calls/{id}/initiate         Initiate a queued call (mock or real)
POST   /calls/{id}/ai-result        Receive AI analysis result
POST   /calls/voice-callback        Webhook from the voice engine
GET    /analytics                   Aggregated call analytics
"""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from database import get_db
from models.call_log import CallStatus
from schemas.call_log import CallLogOut, CallLogListOut, CallLogUpdateFromEngine, VoiceEngineCallbackPayload
import services.call_service as svc

router = APIRouter(tags=["Calls"])


# ── Call logs ─────────────────────────────────────────────────────────────────

@router.get("/calls", response_model=CallLogListOut, summary="List call logs")
def list_calls(
    customer_id: int | None = Query(None),
    campaign_id: int | None = Query(None),
    call_status: CallStatus | None = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=500),
    db: Session = Depends(get_db),
):
    total, items = svc.list_call_logs(
        db, customer_id=customer_id, campaign_id=campaign_id,
        call_status=call_status, skip=skip, limit=limit,
    )
    return {"total": total, "items": items}


@router.get("/calls/{call_id}", response_model=CallLogOut, summary="Get call log by ID")
def get_call(call_id: int, db: Session = Depends(get_db)):
    log = svc.get_call_log(db, call_id)
    if not log:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Call log not found.")
    return log


# ── Initiate call ─────────────────────────────────────────────────────────────

@router.post("/calls/{call_id}/initiate", response_model=CallLogOut, summary="Initiate a queued call")
async def initiate_call(call_id: int, db: Session = Depends(get_db)):
    """
    Triggers a call for the given call log entry. Requires MOCK_CALLS=true or
    the voice engine to be configured. **Will not proceed without customer consent.**
    """
    try:
        log = await svc.initiate_call(db, call_id)
    except PermissionError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))
    return log


# ── Integration endpoints ─────────────────────────────────────────────────────

@router.post(
    "/calls/{call_id}/ai-result",
    response_model=CallLogOut,
    summary="Push AI analysis result for a completed call",
)
def receive_ai_result(call_id: int, data: CallLogUpdateFromEngine, db: Session = Depends(get_db)):
    """
    Called by the AI engine after analysing a call recording/transcript.
    Fields: transcript, intent, sentiment, final_outcome, outcome_notes.
    """
    log = svc.apply_ai_result(db, call_id, data)
    if not log:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Call log not found.")
    return log


@router.post(
    "/calls/voice-callback",
    response_model=CallLogOut,
    summary="Voice engine webhook – call completed",
)
def voice_engine_callback(payload: VoiceEngineCallbackPayload, db: Session = Depends(get_db)):
    """
    Called by the voice engine when a call ends. Matches by external_call_id.
    """
    log = svc.handle_voice_callback(db, payload)
    if not log:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No call found with external_call_id={payload.external_call_id!r}",
        )
    return log


# ── Analytics ─────────────────────────────────────────────────────────────────

@router.get("/analytics", summary="Aggregated call analytics")
def get_analytics(
    campaign_id: int | None = Query(None, description="Filter by campaign"),
    db: Session = Depends(get_db),
):
    return svc.get_analytics(db, campaign_id=campaign_id)
