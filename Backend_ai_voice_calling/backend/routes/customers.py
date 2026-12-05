"""
Customer routes.

Endpoints
---------
POST   /customers/upload       Upload CSV file of customers
GET    /customers               List / search customers
GET    /customers/{id}          Get single customer
POST   /customers               Create single customer
PUT    /customers/{id}          Update customer
DELETE /customers/{id}          Delete customer
"""

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query, status
from sqlalchemy.orm import Session

from database import get_db
from models.customer import ConsentStatus
from schemas.customer import CustomerCreate, CustomerUpdate, CustomerOut, CustomerListOut
from schemas.common import MessageResponse
import services.customer_service as svc

router = APIRouter(prefix="/customers", tags=["Customers"])

ALLOWED_CSV_CONTENT_TYPES = {
    "text/csv",
    "application/csv",
    "application/vnd.ms-excel",
    "text/plain",
    "application/octet-stream",
}


@router.post(
    "/upload",
    summary="Upload customer CSV",
    description=(
        "Upload a CSV file containing customer records. "
        "Required columns: **name**, **phone_number**. "
        "Optional: email, language_preference, consent_status, notes."
    ),
)
async def upload_customers(
    file: UploadFile = File(..., description="CSV file with customer data"),
    db: Session = Depends(get_db),
):
    if file.content_type not in ALLOWED_CSV_CONTENT_TYPES and not (
        file.filename and file.filename.lower().endswith(".csv")
    ):
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="Only CSV files are accepted.",
        )

    contents = await file.read()
    if not contents:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Uploaded file is empty.")

    try:
        result = svc.upload_customers_csv(db, contents)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc))

    return {
        "message": f"CSV processed. {result.created} customers created.",
        **result.to_dict(),
    }


@router.get("", response_model=CustomerListOut, summary="List customers")
def list_customers(
    search: str | None = Query(None, description="Search by name or phone"),
    language: str | None = Query(None, description="Filter by language code"),
    consent_status: ConsentStatus | None = Query(None),
    is_active: bool | None = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=500),
    db: Session = Depends(get_db),
):
    total, items = svc.list_customers(
        db, search=search, language=language,
        consent_status=consent_status, is_active=is_active,
        skip=skip, limit=limit,
    )
    return {"total": total, "items": items}


@router.post("", response_model=CustomerOut, status_code=status.HTTP_201_CREATED, summary="Create customer")
def create_customer(data: CustomerCreate, db: Session = Depends(get_db)):
    try:
        return svc.create_customer(db, data)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc))


@router.get("/{customer_id}", response_model=CustomerOut, summary="Get customer by ID")
def get_customer(customer_id: int, db: Session = Depends(get_db)):
    customer = svc.get_customer(db, customer_id)
    if not customer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found.")
    return customer


@router.put("/{customer_id}", response_model=CustomerOut, summary="Update customer")
def update_customer(customer_id: int, data: CustomerUpdate, db: Session = Depends(get_db)):
    customer = svc.update_customer(db, customer_id, data)
    if not customer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found.")
    return customer


@router.delete(
    "/{customer_id}",
    response_model=MessageResponse,
    summary="Delete customer",
)
def delete_customer(customer_id: int, db: Session = Depends(get_db)):
    success = svc.delete_customer(db, customer_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found.")
    return {"message": f"Customer {customer_id} deleted.", "success": True}
