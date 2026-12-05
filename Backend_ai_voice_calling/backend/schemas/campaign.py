"""
Pydantic schemas for Campaign endpoints.
"""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, field_validator, ConfigDict
from models.campaign import CampaignStatus


class CampaignBase(BaseModel):
    name: str
    product_name: str
    product_description: str
    price: str
    benefits: str
    target_audience: str
    pitch_script: str
    language: str = "en"

    @field_validator("name", "product_name", "product_description", "pitch_script")
    @classmethod
    def not_empty(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Field cannot be empty.")
        return v

    @field_validator("language")
    @classmethod
    def language_code(cls, v: str) -> str:
        return v.strip().lower()


class CampaignCreate(CampaignBase):
    pass


class CampaignUpdate(BaseModel):
    name: Optional[str] = None
    product_name: Optional[str] = None
    product_description: Optional[str] = None
    price: Optional[str] = None
    benefits: Optional[str] = None
    target_audience: Optional[str] = None
    pitch_script: Optional[str] = None
    language: Optional[str] = None
    status: Optional[CampaignStatus] = None


class CampaignOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    product_name: str
    product_description: str
    price: str
    benefits: str
    target_audience: str
    pitch_script: str
    language: str
    status: CampaignStatus
    created_at: datetime
    updated_at: datetime


class CampaignListOut(BaseModel):
    total: int
    items: List[CampaignOut]
