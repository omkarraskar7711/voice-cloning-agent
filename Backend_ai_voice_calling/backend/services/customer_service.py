"""
Business logic for customer management, including CSV bulk upload.
"""

import io
import re
from typing import Optional
import pandas as pd
from sqlalchemy.orm import Session
from sqlalchemy import or_

from models.customer import Customer, ConsentStatus
from schemas.customer import CustomerCreate, CustomerUpdate

PHONE_RE = re.compile(r"^\+?[1-9]\d{6,14}$")

# Required CSV columns (case-insensitive)
REQUIRED_CSV_COLUMNS = {"name", "phone_number"}
OPTIONAL_CSV_COLUMNS = {"email", "language_preference", "consent_status", "notes"}


def _clean_phone(value: str) -> str:
    return re.sub(r"[\s\-\(\)]", "", str(value)).strip()


# ── CRUD ──────────────────────────────────────────────────────────────────────

def create_customer(db: Session, data: CustomerCreate) -> Customer:
    """Create a single customer. Raises ValueError on duplicate phone."""
    if db.query(Customer).filter(Customer.phone_number == data.phone_number).first():
        raise ValueError(f"Customer with phone {data.phone_number} already exists.")
    customer = Customer(**data.model_dump())
    db.add(customer)
    db.commit()
    db.refresh(customer)
    return customer


def get_customer(db: Session, customer_id: int) -> Optional[Customer]:
    return db.query(Customer).filter(Customer.id == customer_id).first()


def list_customers(
    db: Session,
    search: Optional[str] = None,
    language: Optional[str] = None,
    consent_status: Optional[ConsentStatus] = None,
    is_active: Optional[bool] = None,
    skip: int = 0,
    limit: int = 100,
):
    query = db.query(Customer)

    if search:
        pattern = f"%{search}%"
        query = query.filter(
            or_(Customer.name.ilike(pattern), Customer.phone_number.ilike(pattern))
        )
    if language:
        query = query.filter(Customer.language_preference == language)
    if consent_status:
        query = query.filter(Customer.consent_status == consent_status)
    if is_active is not None:
        query = query.filter(Customer.is_active == is_active)

    total = query.count()
    items = query.order_by(Customer.id).offset(skip).limit(limit).all()
    return total, items


def update_customer(db: Session, customer_id: int, data: CustomerUpdate) -> Optional[Customer]:
    customer = get_customer(db, customer_id)
    if not customer:
        return None
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(customer, field, value)
    db.commit()
    db.refresh(customer)
    return customer


def delete_customer(db: Session, customer_id: int) -> bool:
    customer = get_customer(db, customer_id)
    if not customer:
        return False
    db.delete(customer)
    db.commit()
    return True


# ── CSV Upload ────────────────────────────────────────────────────────────────

class CSVUploadResult:
    def __init__(self):
        self.created: int = 0
        self.skipped_duplicates: int = 0
        self.errors: list[dict] = []

    def to_dict(self) -> dict:
        return {
            "created": self.created,
            "skipped_duplicates": self.skipped_duplicates,
            "error_count": len(self.errors),
            "errors": self.errors,
        }


def upload_customers_csv(db: Session, file_bytes: bytes) -> CSVUploadResult:
    """
    Parse a CSV file and bulk-insert customers.

    Required columns : name, phone_number
    Optional columns : email, language_preference, consent_status, notes

    Rows with invalid data are recorded in result.errors but do not abort the
    entire upload.
    """
    result = CSVUploadResult()

    try:
        df = pd.read_csv(io.BytesIO(file_bytes))
    except Exception as exc:
        raise ValueError(f"Could not parse CSV: {exc}") from exc

    # Normalise column names
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

    missing = REQUIRED_CSV_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"CSV is missing required columns: {', '.join(sorted(missing))}")

    for row_idx, row in df.iterrows():
        row_number = int(row_idx) + 2  # 1-based, header is row 1
        name = str(row.get("name", "")).strip()
        phone_raw = str(row.get("phone_number", "")).strip()

        # Basic validation
        if not name or len(name) < 2:
            result.errors.append({"row": row_number, "error": f"Invalid name: {name!r}"})
            continue

        phone = _clean_phone(phone_raw)
        if not PHONE_RE.match(phone):
            result.errors.append({"row": row_number, "error": f"Invalid phone: {phone_raw!r}"})
            continue

        # Duplicate check
        if db.query(Customer).filter(Customer.phone_number == phone).first():
            result.skipped_duplicates += 1
            continue

        # Consent status
        consent_raw = str(row.get("consent_status", "pending")).strip().lower()
        try:
            consent = ConsentStatus(consent_raw)
        except ValueError:
            consent = ConsentStatus.pending

        customer = Customer(
            name=name,
            phone_number=phone,
            email=str(row["email"]).strip() if "email" in df.columns and pd.notna(row.get("email")) else None,
            language_preference=str(row.get("language_preference", "en")).strip().lower() or "en",
            consent_status=consent,
            notes=str(row["notes"]).strip() if "notes" in df.columns and pd.notna(row.get("notes")) else None,
        )
        db.add(customer)
        result.created += 1

    db.commit()
    return result
