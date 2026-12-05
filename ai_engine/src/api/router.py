"""
FastAPI router for AI Engine.

Provides endpoints for voice calling integration.
"""

import logging
from typing import Dict, Optional
from datetime import datetime

# Simple response classes without pydantic for MVP
class APIResponse:
    """Simple API response wrapper."""
    def __init__(self, **kwargs):
        for k, v in kwargs.items():
            setattr(self, k, v)

logger = logging.getLogger(__name__)

# Try to import FastAPI, fallback if not available
try:
    from fastapi import APIRouter, HTTPException, Body
    from fastapi.responses import JSONResponse
    HAS_FASTAPI = True
except ImportError:
    logger.warning("FastAPI not installed. API endpoints will not be available.")
    HAS_FASTAPI = False
    APIRouter = None

from ..conversation import process_conversation
from ..intent import predict_intent
from ..sentiment import predict_sentiment
from ..language import detect_language
from ..campaign import CSVHandler, get_campaign_manager

# Create router only if FastAPI is available
if HAS_FASTAPI:
    ai_router = APIRouter(prefix="/api/ai", tags=["ai-engine"])
    
    @ai_router.get("/health")
    async def health_check():
        """Health check endpoint."""
        return {
            "status": "ok",
            "module": "ai-engine",
            "timestamp": datetime.now().isoformat(),
            "models_loaded": {
                "intent": True,
                "sentiment": True,
                "language": True
            }
        }
    
    @ai_router.post("/chat")
    async def chat_endpoint(
        customer_id: str = Body(...),
        customer_name: str = Body(...),
        transcript: str = Body(...),
        campaign_id: Optional[str] = Body(None),
        session_id: Optional[str] = Body(None),
        language: Optional[str] = Body(None)
    ):
        """
        Main chat endpoint - process customer message.
        
        This is the primary endpoint that voice engine will call.
        """
        try:
            result = process_conversation(
                customer_id=customer_id,
                customer_name=customer_name,
                transcript=transcript,
                campaign_id=campaign_id,
                session_id=session_id
            )
            return result
        except Exception as e:
            logger.error(f"Chat endpoint error: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    @ai_router.post("/detect-intent")
    async def detect_intent_endpoint(
        text: str = Body(...),
        language: Optional[str] = Body(None)
    ):
        """Detect intent from text."""
        try:
            result = predict_intent(text, language)
            return result
        except Exception as e:
            logger.error(f"Intent detection error: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    @ai_router.post("/analyze-sentiment")
    async def analyze_sentiment_endpoint(
        text: str = Body(...),
        language: str = Body(...)
    ):
        """Analyze sentiment from text."""
        try:
            result = predict_sentiment(text, language)
            return result
        except Exception as e:
            logger.error(f"Sentiment analysis error: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    @ai_router.post("/detect-language")
    async def detect_language_endpoint(
        text: str = Body(...)
    ):
        """Detect language from text."""
        try:
            result = detect_language(text)
            return result
        except Exception as e:
            logger.error(f"Language detection error: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    @ai_router.post("/campaign/create")
    async def create_campaign_endpoint(
        campaign_id: str = Body(...),
        name: str = Body(...),
        product_name: Optional[str] = Body(None),
        product_price: Optional[str] = Body(None),
        product_benefits: Optional[list] = Body(None),
        csv_path: Optional[str] = Body(None)
    ):
        """Create a new campaign."""
        try:
            manager = get_campaign_manager()
            
            # Build product info
            product_info = None
            if product_name:
                product_info = {
                    "name": product_name,
                    "price": product_price or "₹5,000/year",
                    "benefits": product_benefits or [],
                    "description": f"Premium {product_name}"
                }
            
            campaign = manager.create_campaign(
                campaign_id=campaign_id,
                name=name,
                product_info=product_info,
                csv_path=csv_path
            )
            
            return campaign
        except Exception as e:
            logger.error(f"Create campaign error: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    @ai_router.post("/csv/update")
    async def update_csv_endpoint(
        csv_path: str = Body(...),
        customer_id: str = Body(...),
        status: str = Body(...),
        response: str = Body(...),
        sentiment: str = Body(...),
        notes: str = Body(""),
        next_call_date: Optional[str] = Body(None)
    ):
        """Update customer record in CSV after call."""
        try:
            CSVHandler.update_call_result(
                csv_path=csv_path,
                customer_id=customer_id,
                status=status,
                response=response,
                sentiment=sentiment,
                notes=notes,
                next_call_date=next_call_date
            )
            return {"success": True, "customer_id": customer_id}
        except Exception as e:
            logger.error(f"CSV update error: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    @ai_router.get("/csv/pending")
    async def get_pending_customers_endpoint(
        csv_path: str,
        limit: Optional[int] = 10
    ):
        """Get pending customers from CSV."""
        try:
            customers = CSVHandler.get_pending_customers(csv_path, limit)
            return {"customers": customers, "count": len(customers)}
        except Exception as e:
            logger.error(f"Get pending customers error: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    @ai_router.get("/csv/callbacks")
    async def get_callback_customers_endpoint(
        csv_path: str
    ):
        """Get customers due for callback."""
        try:
            customers = CSVHandler.get_callback_customers(csv_path)
            return {"customers": customers, "count": len(customers)}
        except Exception as e:
            logger.error(f"Get callback customers error: {e}")
            raise HTTPException(status_code=500, detail=str(e))

else:
    # Dummy router if FastAPI not available
    ai_router = None
