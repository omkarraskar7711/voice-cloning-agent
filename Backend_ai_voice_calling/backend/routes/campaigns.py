"""
Campaign routes.

Endpoints
---------
POST   /campaigns               Create campaign
GET    /campaigns               List campaigns
GET    /campaigns/{id}          Get campaign
PUT    /campaigns/{id}          Update campaign
DELETE /campaigns/{id}          Delete campaign
POST   /campaigns/{id}/start    Start (activate) campaign
POST   /campaigns/{id}/stop     Stop (pause) campaign
POST   /campaigns/{id}/enqueue  Enqueue calls for active campaign
POST   /campaigns/{id}/run      Enqueue + immediately run all queued calls
POST   /campaigns/{id}/retry    Retry failed calls
"""

import asyncio  # kept for potential future use
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from database import get_db
from models.campaign import CampaignStatus
from schemas.campaign import CampaignCreate, CampaignUpdate, CampaignOut, CampaignListOut
from schemas.common import MessageResponse
import services.campaign_service as campaign_svc
import services.call_service as call_svc
from services.queue_runner import run_queue

router = APIRouter(prefix="/campaigns", tags=["Campaigns"])


@router.post("", response_model=CampaignOut, status_code=status.HTTP_201_CREATED, summary="Create campaign")
def create_campaign(data: CampaignCreate, db: Session = Depends(get_db)):
    return campaign_svc.create_campaign(db, data)


@router.get("", response_model=CampaignListOut, summary="List campaigns")
def list_campaigns(
    status_filter: CampaignStatus | None = Query(None, alias="status"),
    language: str | None = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=500),
    db: Session = Depends(get_db),
):
    total, items = campaign_svc.list_campaigns(db, status=status_filter, language=language, skip=skip, limit=limit)
    return {"total": total, "items": items}


@router.get("/{campaign_id}", response_model=CampaignOut, summary="Get campaign by ID")
def get_campaign(campaign_id: int, db: Session = Depends(get_db)):
    campaign = campaign_svc.get_campaign(db, campaign_id)
    if not campaign:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Campaign not found.")
    return campaign


@router.put("/{campaign_id}", response_model=CampaignOut, summary="Update campaign")
def update_campaign(campaign_id: int, data: CampaignUpdate, db: Session = Depends(get_db)):
    campaign = campaign_svc.update_campaign(db, campaign_id, data)
    if not campaign:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Campaign not found.")
    return campaign


@router.delete("/{campaign_id}", response_model=MessageResponse, summary="Delete campaign")
def delete_campaign(campaign_id: int, db: Session = Depends(get_db)):
    success = campaign_svc.delete_campaign(db, campaign_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Campaign not found.")
    return {"message": f"Campaign {campaign_id} deleted.", "success": True}


@router.post("/{campaign_id}/start", response_model=CampaignOut, summary="Start campaign")
def start_campaign(campaign_id: int, db: Session = Depends(get_db)):
    try:
        campaign = campaign_svc.start_campaign(db, campaign_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
    if not campaign:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Campaign not found.")
    return campaign


@router.post("/{campaign_id}/stop", response_model=CampaignOut, summary="Stop (pause) campaign")
def stop_campaign(campaign_id: int, db: Session = Depends(get_db)):
    try:
        campaign = campaign_svc.stop_campaign(db, campaign_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
    if not campaign:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Campaign not found.")
    return campaign


@router.post("/{campaign_id}/enqueue", summary="Enqueue calls for campaign")
def enqueue_calls(campaign_id: int, db: Session = Depends(get_db)):
    try:
        count = call_svc.enqueue_campaign_calls(db, campaign_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
    return {"message": f"{count} calls queued for campaign {campaign_id}.", "queued": count}


@router.post(
    "/{campaign_id}/run",
    summary="Enqueue + run all calls for campaign",
    description=(
        "Queues calls for all consenting customers then immediately starts processing "
        "them in the background. Returns instantly — monitor progress via `GET /calls`."
    ),
)
def run_campaign(campaign_id: int, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    """Enqueue all calls then kick off the queue runner as a background task."""
    try:
        queued = call_svc.enqueue_campaign_calls(db, campaign_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))

    # Pass the same db session so the background task sees the just-committed rows.
    background_tasks.add_task(run_queue, campaign_id, db)
    return {
        "message": f"{queued} calls queued and processing started for campaign {campaign_id}.",
        "queued": queued,
        "status": "running",
    }


@router.post("/{campaign_id}/retry", summary="Retry failed calls")
def retry_calls(campaign_id: int, db: Session = Depends(get_db)):
    count = call_svc.retry_failed_calls(db, campaign_id)
    return {"message": f"{count} calls re-queued for retry.", "requeued": count}
