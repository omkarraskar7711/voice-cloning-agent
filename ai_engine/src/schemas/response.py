"""Response schemas for AI Engine API."""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime


class IntentResponse(BaseModel):
    """Response for intent classification."""
    
    intent: str = Field(..., description="Predicted intent")
    confidence: float = Field(..., description="Prediction confidence (0-1)")
    all_probabilities: Optional[Dict[str, float]] = Field(
        None,
        description="Probabilities for all intent classes"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "intent": "interested",
                "confidence": 0.87,
                "all_probabilities": {
                    "interested": 0.87,
                    "pricing_question": 0.08,
                    "product_question": 0.05
                }
            }
        }


class SentimentResponse(BaseModel):
    """Response for sentiment analysis."""
    
    sentiment: str = Field(..., description="Predicted sentiment")
    confidence: float = Field(..., description="Prediction confidence (0-1)")
    language: str = Field(..., description="Language analyzed")
    
    class Config:
        json_schema_extra = {
            "example": {
                "sentiment": "positive",
                "confidence": 0.75,
                "language": "hindi"
            }
        }


class LanguageDetectionResponse(BaseModel):
    """Response for language detection."""
    
    language: str = Field(..., description="Detected language")
    confidence: float = Field(..., description="Detection confidence (0-1)")
    supported: bool = Field(..., description="Whether language is supported")
    
    class Config:
        json_schema_extra = {
            "example": {
                "language": "hindi",
                "confidence": 0.95,
                "supported": True
            }
        }


class ConversationResponse(BaseModel):
    """Complete response from conversation engine."""
    
    # Request info
    customer_id: str = Field(..., description="Customer identifier")
    session_id: str = Field(..., description="Session identifier")
    transcript: str = Field(..., description="Customer's message")
    
    # Analysis results
    language: str = Field(..., description="Detected language")
    intent: str = Field(..., description="Detected intent")
    sentiment: str = Field(..., description="Detected sentiment")
    
    # Confidence scores
    intent_confidence: float = Field(..., description="Intent prediction confidence")
    sentiment_confidence: Optional[float] = Field(None, description="Sentiment confidence")
    
    # AI response
    response: str = Field(..., description="AI-generated response text")
    action: str = Field(..., description="Recommended action")
    
    # Additional fields
    human_escalation: bool = Field(False, description="Whether human agent is needed")
    callback_time: Optional[datetime] = Field(None, description="Scheduled callback time")
    knowledge_sources: List[str] = Field(
        default_factory=list,
        description="Knowledge sources used"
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
                "transcript": "कितना खर्चा आएगा",
                "language": "hindi",
                "intent": "pricing_question",
                "sentiment": "neutral",
                "intent_confidence": 0.86,
                "sentiment_confidence": 0.72,
                "response": "इसका प्रीमियम केवल ₹5000 प्रति वर्ष है...",
                "action": "answer_question",
                "human_escalation": False,
                "callback_time": None,
                "knowledge_sources": ["pricing_details.pdf"],
                "metadata": {}
            }
        }


class ChatResponse(ConversationResponse):
    """Alias for ConversationResponse for chat endpoint."""
    pass


class KnowledgeQueryResponse(BaseModel):
    """Response for knowledge base query."""
    
    query: str = Field(..., description="Original query")
    results: List[Dict[str, Any]] = Field(..., description="Retrieved documents")
    answer: Optional[str] = Field(None, description="Generated answer")
    sources: List[str] = Field(..., description="Source documents")
    
    class Config:
        json_schema_extra = {
            "example": {
                "query": "What is the premium?",
                "results": [
                    {
                        "text": "Premium starts from ₹5000/year",
                        "score": 0.85,
                        "source": "pricing_details.pdf"
                    }
                ],
                "answer": "The premium starts from ₹5000 per year...",
                "sources": ["pricing_details.pdf"]
            }
        }


class HealthResponse(BaseModel):
    """Health check response."""
    
    status: str = Field(..., description="Service status")
    module: str = Field(..., description="Module name")
    models_loaded: Dict[str, bool] = Field(..., description="Model loading status")
    timestamp: datetime = Field(default_factory=datetime.now)
