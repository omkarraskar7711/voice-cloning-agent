"""Request schemas for AI Engine API."""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """Request for conversational AI processing."""
    
    customer_id: str = Field(..., description="Unique customer identifier")
    session_id: str = Field(..., description="Conversation session ID")
    transcript: str = Field(..., description="Customer's speech transcript")
    language: Optional[str] = Field(None, description="Detected or preferred language")
    campaign_id: Optional[str] = Field(None, description="Campaign identifier")
    conversation_history: Optional[List[Dict[str, str]]] = Field(
        default_factory=list,
        description="Previous conversation turns"
    )
    metadata: Optional[Dict[str, Any]] = Field(
        default_factory=dict,
        description="Additional metadata"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "customer_id": "C001",
                "session_id": "S001",
                "transcript": "हाँ मुझे दिलचस्पी है",
                "language": "hindi",
                "campaign_id": "CAMP001",
                "conversation_history": [
                    {"role": "agent", "message": "नमस्ते, क्या आप हमारे बारे में सुनना चाहेंगे?"}
                ]
            }
        }


class IntentRequest(BaseModel):
    """Request for intent classification."""
    
    text: str = Field(..., description="Text to classify")
    language: Optional[str] = Field(None, description="Language hint")
    
    class Config:
        json_schema_extra = {
            "example": {
                "text": "call me later please",
                "language": "english"
            }
        }


class SentimentRequest(BaseModel):
    """Request for sentiment analysis."""
    
    text: str = Field(..., description="Text to analyze")
    language: str = Field(..., description="Language of the text (hindi/marathi)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "text": "यह बहुत अच्छा है",
                "language": "hindi"
            }
        }


class LanguageDetectionRequest(BaseModel):
    """Request for language detection."""
    
    text: str = Field(..., description="Text to detect language from")
    
    class Config:
        json_schema_extra = {
            "example": {
                "text": "mujhe interest hai"
            }
        }


class KnowledgeUploadRequest(BaseModel):
    """Request for uploading knowledge documents."""
    
    campaign_id: str = Field(..., description="Campaign to associate knowledge with")
    document_name: str = Field(..., description="Document name")
    document_type: str = Field(..., description="Document type (pdf/txt/csv)")
    metadata: Optional[Dict[str, Any]] = Field(
        default_factory=dict,
        description="Document metadata"
    )


class KnowledgeQueryRequest(BaseModel):
    """Request for querying knowledge base."""
    
    query: str = Field(..., description="Query text")
    campaign_id: Optional[str] = Field(None, description="Campaign to filter by")
    top_k: int = Field(3, description="Number of results to return")
    language: Optional[str] = Field(None, description="Query language")
    
    class Config:
        json_schema_extra = {
            "example": {
                "query": "What is the premium amount?",
                "campaign_id": "CAMP001",
                "top_k": 3,
                "language": "english"
            }
        }
