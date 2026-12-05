"""Customer-related schemas."""

from typing import Optional
from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field


class CustomerStatus(str, Enum):
    """Customer status enumeration."""
    PENDING = "pending"
    CALLING = "calling"
    INTERESTED = "interested"
    NOT_INTERESTED = "not_interested"
    CALLBACK = "callback"
    CONVERTED = "converted"
    WRONG_NUMBER = "wrong_number"
    NO_ANSWER = "no_answer"
    HUMAN_ESCALATION = "human_escalation"


class Customer(BaseModel):
    """Customer model."""
    
    customer_id: str = Field(..., description="Unique customer ID")
    name: str = Field(..., description="Customer name")
    phone: str = Field(..., description="Phone number")
    language: str = Field("hindi", description="Preferred language")
    
    # Campaign info
    campaign_id: Optional[str] = Field(None, description="Associated campaign")
    product: Optional[str] = Field(None, description="Product of interest")
    
    # Status tracking
    status: CustomerStatus = Field(CustomerStatus.PENDING, description="Current status")
    response: Optional[str] = Field(None, description="Customer response type")
    sentiment: Optional[str] = Field(None, description="Overall sentiment")
    
    # Call tracking
    call_count: int = Field(0, description="Number of calls made")
    last_call_date: Optional[datetime] = Field(None, description="Last call timestamp")
    next_call_date: Optional[datetime] = Field(None, description="Next scheduled call")
    
    # Notes
    notes: Optional[str] = Field(None, description="Additional notes")
    
    class Config:
        json_schema_extra = {
            "example": {
                "customer_id": "C001",
                "name": "Rahul Kumar",
                "phone": "+919876543210",
                "language": "hindi",
                "campaign_id": "CAMP001",
                "product": "health_insurance",
                "status": "interested",
                "response": "wants_details",
                "sentiment": "positive",
                "call_count": 1,
                "last_call_date": "2026-12-05T10:30:00",
                "next_call_date": "2026-12-07T15:00:00",
                "notes": "Asked about premium costs"
            }
        }


class CallResult(BaseModel):
    """Result of a call interaction."""
    
    customer_id: str = Field(..., description="Customer ID")
    session_id: str = Field(..., description="Call session ID")
    campaign_id: str = Field(..., description="Campaign ID")
    
    # Call details
    call_start: datetime = Field(..., description="Call start time")
    call_end: datetime = Field(..., description="Call end time")
    call_duration_seconds: int = Field(..., description="Call duration")
    
    # Analysis results
    detected_language: str = Field(..., description="Detected language")
    primary_intent: str = Field(..., description="Primary customer intent")
    overall_sentiment: str = Field(..., description="Overall sentiment")
    
    # Outcome
    status: CustomerStatus = Field(..., description="Resulting customer status")
    action_taken: str = Field(..., description="Action taken")
    human_escalation: bool = Field(False, description="Escalated to human")
    
    # Follow-up
    callback_scheduled: bool = Field(False, description="Callback scheduled")
    callback_time: Optional[datetime] = Field(None, description="Scheduled callback time")
    
    # Conversation summary
    turn_count: int = Field(..., description="Number of conversation turns")
    conversation_summary: Optional[str] = Field(None, description="Summary of conversation")
    key_points: Optional[list[str]] = Field(
        default_factory=list,
        description="Key points from conversation"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "customer_id": "C001",
                "session_id": "S001",
                "campaign_id": "CAMP001",
                "call_start": "2026-12-05T10:30:00",
                "call_end": "2026-12-05T10:35:00",
                "call_duration_seconds": 300,
                "detected_language": "hindi",
                "primary_intent": "interested",
                "overall_sentiment": "positive",
                "status": "interested",
                "action_taken": "send_details",
                "human_escalation": False,
                "callback_scheduled": True,
                "callback_time": "2026-12-07T15:00:00",
                "turn_count": 5,
                "conversation_summary": "Customer interested in health insurance, asked about pricing",
                "key_points": ["Interested in family coverage", "Budget-conscious"]
            }
        }
