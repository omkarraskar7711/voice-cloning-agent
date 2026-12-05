"""
Callback scheduling routes.

Endpoints
---------
POST   /callbacks           Schedule a callback
GET    /callbacks            List callbacks
GET    /callbacks/{id}       Get callback
PUT    /callbacks/{id}       Update callback
DELETE /callbacks/{id}       Cancel / delete callback
"""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from database import get_db
from models.callback import CallbackStatus
from schemas.callback import CallbackCreate, CallbackUpdate, CallbackOut, CallbackListOut
from schemas.common import MessageResponse
import services.callback_service as svc

router = APIRouter(prefix="/callbacks", tags=["Callbacks"])


@router.post("", response_model=CallbackOut, status_code=status.HTTP_201_CREATED, summary="Schedule a callback")
def create_callback(data: CallbackCreate, db: Session = Depends(get_db)):
    try:
        return svc.create_callback(db, data)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc))


@router.get("", response_model=CallbackListOut, summary="List callbacks")
def list_callbacks(
    customer_id: int | None = Query(None),
    campaign_id: int | None = Query(None),
    callback_status: CallbackStatus | None = Query(None, alias="status"),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=500),
    db: Session = Depends(get_db),
):
    total, items = svc.list_callbacks(
        db, customer_id=customer_id, campaign_id=campaign_id,
        status=callback_status, skip=skip, limit=limit,
    )
    return {"total": total, "items": items}


@router.get("/{callback_id}", response_model=CallbackOut, summary="Get callback by ID")
def get_callback(callback_id: int, db: Session = Depends(get_db)):
    cb = svc.get_callback(db, callback_id)
    if not cb:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Callback not found.")
    return cb


@router.put("/{callback_id}", response_model=CallbackOut, summary="Update callback")
def update_callback(callback_id: int, data: CallbackUpdate, db: Session = Depends(get_db)):
    cb = svc.update_callback(db, callback_id, data)
    if not cb:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Callback not found.")
    return cb


@router.delete("/{callback_id}", response_model=MessageResponse, summary="Delete callback")
def delete_callback(callback_id: int, db: Session = Depends(get_db)):
    success = svc.delete_callback(db, callback_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Callback not found.")
    return {"message": f"Callback {callback_id} deleted.", "success": True}
