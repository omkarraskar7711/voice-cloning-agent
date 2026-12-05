"""
Business logic for callback scheduling.
"""

from typing import Optional
from sqlalchemy.orm import Session

from models.callback import Callback, CallbackStatus
from schemas.callback import CallbackCreate, CallbackUpdate


def create_callback(db: Session, data: CallbackCreate) -> Callback:
    callback = Callback(**data.model_dump())
    db.add(callback)
    db.commit()
    db.refresh(callback)
    return callback


def get_callback(db: Session, callback_id: int) -> Optional[Callback]:
    return db.query(Callback).filter(Callback.id == callback_id).first()


def list_callbacks(
    db: Session,
    customer_id: Optional[int] = None,
    campaign_id: Optional[int] = None,
    status: Optional[CallbackStatus] = None,
    skip: int = 0,
    limit: int = 100,
):
    query = db.query(Callback)
    if customer_id:
        query = query.filter(Callback.customer_id == customer_id)
    if campaign_id:
        query = query.filter(Callback.campaign_id == campaign_id)
    if status:
        query = query.filter(Callback.status == status)

    total = query.count()
    items = query.order_by(Callback.scheduled_at.asc()).offset(skip).limit(limit).all()
    return total, items


def update_callback(db: Session, callback_id: int, data: CallbackUpdate) -> Optional[Callback]:
    callback = get_callback(db, callback_id)
    if not callback:
        return None
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(callback, field, value)
    db.commit()
    db.refresh(callback)
    return callback


def delete_callback(db: Session, callback_id: int) -> bool:
    callback = get_callback(db, callback_id)
    if not callback:
        return False
    db.delete(callback)
    db.commit()
    return True
