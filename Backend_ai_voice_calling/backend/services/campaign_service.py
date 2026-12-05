"""
Business logic for campaign management.
"""

from typing import Optional
from sqlalchemy.orm import Session

from models.campaign import Campaign, CampaignStatus
from schemas.campaign import CampaignCreate, CampaignUpdate


def create_campaign(db: Session, data: CampaignCreate) -> Campaign:
    campaign = Campaign(**data.model_dump())
    db.add(campaign)
    db.commit()
    db.refresh(campaign)
    return campaign


def get_campaign(db: Session, campaign_id: int) -> Optional[Campaign]:
    return db.query(Campaign).filter(Campaign.id == campaign_id).first()


def list_campaigns(
    db: Session,
    status: Optional[CampaignStatus] = None,
    language: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
):
    query = db.query(Campaign)
    if status:
        query = query.filter(Campaign.status == status)
    if language:
        query = query.filter(Campaign.language == language)

    total = query.count()
    items = query.order_by(Campaign.id.desc()).offset(skip).limit(limit).all()
    return total, items


def update_campaign(db: Session, campaign_id: int, data: CampaignUpdate) -> Optional[Campaign]:
    campaign = get_campaign(db, campaign_id)
    if not campaign:
        return None
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(campaign, field, value)
    db.commit()
    db.refresh(campaign)
    return campaign


def delete_campaign(db: Session, campaign_id: int) -> bool:
    campaign = get_campaign(db, campaign_id)
    if not campaign:
        return False
    db.delete(campaign)
    db.commit()
    return True


def start_campaign(db: Session, campaign_id: int) -> Optional[Campaign]:
    """Transition campaign → active.  Creates the initial call queue."""
    campaign = get_campaign(db, campaign_id)
    if not campaign:
        return None
    if campaign.status == CampaignStatus.active:
        raise ValueError("Campaign is already active.")
    if campaign.status == CampaignStatus.cancelled:
        raise ValueError("Cannot restart a cancelled campaign.")

    campaign.status = CampaignStatus.active
    db.commit()
    db.refresh(campaign)
    return campaign


def stop_campaign(db: Session, campaign_id: int) -> Optional[Campaign]:
    """Transition campaign → paused."""
    campaign = get_campaign(db, campaign_id)
    if not campaign:
        return None
    if campaign.status not in (CampaignStatus.active,):
        raise ValueError(f"Cannot stop a campaign in '{campaign.status}' state.")

    campaign.status = CampaignStatus.paused
    db.commit()
    db.refresh(campaign)
    return campaign
