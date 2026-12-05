"""
AI Engine Integration for Voice Engine.

Replaces mock AI handler with real AI Engine HTTP calls.
"""

import logging
import os
import httpx
from typing import Optional

logger = logging.getLogger(__name__)

# AI Engine URL from environment
AI_ENGINE_URL = os.getenv("AI_ENGINE_URL", "http://localhost:8000/api/ai")


async def ai_handler(
    transcript: str,
    customer_name: str = "Customer",
    customer_id: str = "unknown",
    campaign_id: Optional[str] = None,
    session_id: Optional[str] = None
) -> str:
    """
    Call AI Engine for intelligent response.
    
    Args:
        transcript: What customer said
        customer_name: Customer's name
        customer_id: Customer ID
        campaign_id: Campaign ID (optional)
        session_id: Session ID (optional)
    
    Returns:
        AI-generated response text
    """
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{AI_ENGINE_URL}/chat",
                json={
                    "customer_id": customer_id,
                    "customer_name": customer_name,
                    "transcript": transcript,
                    "campaign_id": campaign_id,
                    "session_id": session_id
                }
            )
            response.raise_for_status()
            result = response.json()
            
            logger.info(f"AI Response | Intent: {result.get('intent')} | "
                       f"Sentiment: {result.get('sentiment')}")
            
            return result.get("response", "Thank you for your time.")
            
    except httpx.HTTPError as e:
        logger.error(f"AI Engine HTTP error: {e}")
        # Fallback to simple response
        return "Thank you for your interest. We'll get back to you soon."
    except Exception as e:
        logger.error(f"AI Engine error: {e}")
        return "We're experiencing technical difficulties. Please try again later."


def get_ai_handler():
    """Factory function to get AI handler (compatible with voice engine)."""
    return ai_handler
