"""Campaign-related schemas."""

from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field


class CampaignStatus(str, Enum):
    """Campaign status enumeration."""
    DRAFT = "draft"
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class CampaignConfig(BaseModel):
    """Campaign configuration."""
    
    # Basic info
    name: str = Field(..., description="Campaign name")
    product_name: str = Field(..., description="Product being sold")
    product_description: str = Field(..., description="Product description")
    product_price: str = Field(..., description="Product price")
    product_benefits: List[str] = Field(..., description="List of product benefits")
    
    # Sales pitch
    sales_pitch: str = Field(..., description="Opening sales pitch")
    objection_handling: Optional[Dict[str, str]] = Field(
        default_factory=dict,
        description="Common objections and responses"
    )
    
    # Target settings
    target_language: str = Field("hindi", description="Primary target language")
    supported_languages: List[str] = Field(
        default_factory=lambda: ["hindi", "english", "hinglish"],
        description="Supported languages"
    )
    
    # Call settings
    max_call_duration: int = Field(300, description="Max call duration in seconds")
    max_retry_attempts: int = Field(3, description="Max retry attempts")
    retry_interval_hours: int = Field(24, description="Hours between retries")
    
    # Knowledge base
    knowledge_base_path: Optional[str] = Field(
        None,
        description="Path to knowledge base documents"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "Health Insurance Q4 2026",
                "product_name": "Premium Health Insurance",
                "product_description": "Comprehensive health coverage with cashless hospitalization",
                "product_price": "₹5,000/year",
                "product_benefits": [
                    "Cashless hospitalization at 10,000+ hospitals",
                    "No claim limit",
                    "Free annual health checkup",
                    "24/7 customer support"
                ],
                "sales_pitch": "नमस्ते {name} जी, मैं ABC Insurance से बोल रहा हूँ...",
                "target_language": "hindi",
                "max_call_duration": 300
            }
        }


class Campaign(BaseModel):
    """Complete campaign model."""
    
    campaign_id: str = Field(..., description="Unique campaign ID")
    config: CampaignConfig = Field(..., description="Campaign configuration")
    status: CampaignStatus = Field(CampaignStatus.DRAFT, description="Campaign status")
    
    # Statistics
    total_customers: int = Field(0, description="Total customers in campaign")
    calls_made: int = Field(0, description="Total calls made")
    calls_answered: int = Field(0, description="Calls answered")
    interested_count: int = Field(0, description="Interested customers")
    not_interested_count: int = Field(0, description="Not interested customers")
    callback_count: int = Field(0, description="Callbacks scheduled")
    converted_count: int = Field(0, description="Successful conversions")
    
    # Timestamps
    created_at: datetime = Field(default_factory=datetime.now)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    # CSV file path
    customer_csv_path: Optional[str] = Field(None, description="Path to customer CSV")
    
    class Config:
        json_schema_extra = {
            "example": {
                "campaign_id": "CAMP001",
                "config": {
                    "name": "Health Insurance Q4 2026",
                    "product_name": "Premium Health Insurance",
                    "product_price": "₹5,000/year"
                },
                "status": "active",
                "total_customers": 1000,
                "calls_made": 250,
                "calls_answered": 180,
                "interested_count": 45
            }
        }
