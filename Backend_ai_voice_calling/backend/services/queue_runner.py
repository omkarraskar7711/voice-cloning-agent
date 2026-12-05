"""
Call Queue Runner
-----------------
Background task that picks up CallLog entries in 'queued' status and
initiates them one by one, respecting the MAX_CONCURRENT_CALLS limit.

Usage (called from a route or lifespan):
    from services.queue_runner import run_queue
    background_tasks.add_task(run_queue, campaign_id)
"""

import asyncio
import logging
from typing import Optional
from sqlalchemy.orm import Session

from database import SessionLocal
from models.call_log import CallLog, CallStatus
from models.campaign import Campaign, CampaignStatus
from services.call_service import initiate_call
from config import settings

logger = logging.getLogger(__name__)


async def run_queue(campaign_id: int, db: Optional[Session] = None) -> dict:
    """
    Process all queued calls for a campaign.

    - Runs up to MAX_CONCURRENT_CALLS simultaneously.
    - Stops immediately if the campaign is paused or cancelled mid-run.
    - Returns a summary dict: {attempted, succeeded, failed}.

    Parameters
    ----------
    campaign_id : int
    db : Session, optional
        Inject a session (used in tests).  When None, opens its own SessionLocal.
    """
    own_session = db is None
    if own_session:
        db = SessionLocal()

    summary = {"attempted": 0, "succeeded": 0, "failed": 0}

    try:
        campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
        if not campaign:
            logger.warning("Queue runner: campaign %d not found.", campaign_id)
            return summary

        queued_ids = [
            row.id
            for row in db.query(CallLog.id)
            .filter(
                CallLog.campaign_id == campaign_id,
                CallLog.call_status == CallStatus.queued,
            )
            .all()
        ]

        logger.info(
            "Queue runner: campaign %d – %d calls to process (concurrency=%d).",
            campaign_id,
            len(queued_ids),
            settings.max_concurrent_calls,
        )

        semaphore = asyncio.Semaphore(settings.max_concurrent_calls)

        async def _process(call_id: int):
            async with semaphore:
                # Re-check campaign status before each call
                fresh = db.query(Campaign).filter(Campaign.id == campaign_id).first()
                if fresh and fresh.status != CampaignStatus.active:
                    logger.info(
                        "Queue runner: campaign %d paused/stopped – skipping call %d.",
                        campaign_id, call_id,
                    )
                    return

                summary["attempted"] += 1
                try:
                    await initiate_call(db, call_id)
                    summary["succeeded"] += 1
                    logger.info("Queue runner: call %d completed.", call_id)
                except PermissionError as exc:
                    summary["failed"] += 1
                    logger.warning("Queue runner: call %d blocked – %s", call_id, exc)
                except Exception as exc:
                    summary["failed"] += 1
                    logger.error("Queue runner: call %d failed – %s", call_id, exc, exc_info=True)

        await asyncio.gather(*[_process(cid) for cid in queued_ids])

    finally:
        if own_session:
            db.close()

    logger.info("Queue runner: campaign %d done – %s", campaign_id, summary)
    return summary
