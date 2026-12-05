"""
Pydantic schemas for Customer endpoints.
"""

import re
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, field_validator, EmailStr, ConfigDict
from models.customer import ConsentStatus


PHONE_RE = re.compile(r"^\+?[1-9]\d{6,14}$")


def _validate_phone(v: str) -> str:
    cleaned = re.sub(r"[\s\-\(\)]", "", v)
    if not PHONE_RE.match(cleaned):
        raise ValueError(
            "Phone number must be in E.164 format (e.g. +919876543210) "
            "or a 7–15 digit number."
        )
    return cleaned


class CustomerBase(BaseModel):
    name: str
    phone_number: str
    email: Optional[EmailStr] = None
    language_preference: str = "en"
    consent_status: ConsentStatus = ConsentStatus.pending
    notes: Optional[str] = None

    @field_validator("name")
    @classmethod
    def name_not_empty(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Name cannot be empty.")
        if len(v) < 2:
            raise ValueError("Name must be at least 2 characters.")
        return v

    @field_validator("phone_number")
    @classmethod
    def phone_valid(cls, v: str) -> str:
        return _validate_phone(v)

    @field_validator("language_preference")
    @classmethod
    def language_code(cls, v: str) -> str:
        v = v.strip().lower()
        if len(v) not in (2, 5):  # e.g. "en", "hi", "en-US"
            raise ValueError("language_preference must be a 2-letter ISO 639-1 code (e.g. 'en', 'hi').")
        return v


class CustomerCreate(CustomerBase):
    pass


class CustomerUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    language_preference: Optional[str] = None
    consent_status: Optional[ConsentStatus] = None
    is_active: Optional[bool] = None
    notes: Optional[str] = None

    @field_validator("name")
    @classmethod
    def name_not_empty(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            v = v.strip()
            if len(v) < 2:
                raise ValueError("Name must be at least 2 characters.")
        return v


class CustomerOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    phone_number: str
    email: Optional[str]
    language_preference: str
    consent_status: ConsentStatus
    is_active: bool
    notes: Optional[str]
    created_at: datetime
    updated_at: datetime


class CustomerListOut(BaseModel):
    total: int
    items: List[CustomerOut]
