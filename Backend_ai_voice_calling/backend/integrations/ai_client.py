"""
AI Engine Client for Backend.

Provides methods to call AI Engine endpoints.
"""

import logging
import httpx
from typing import Dict, Optional

logger = logging.getLogger(__name__)


class AIEngineClient:
    """Client for AI Engine integration."""
    
    def __init__(self, base_url: str = "http://localhost:8000/api/ai"):
        """
        Initialize AI Engine client.
        
        Args:
            base_url: AI Engine base URL
        """
        self.base_url = base_url.rstrip("/")
        self.timeout = 30.0
    
    async def process_conversation(
        self,
        customer_id: str,
        customer_name: str,
        transcript: str,
        campaign_id: Optional[str] = None,
        session_id: Optional[str] = None
    ) -> Dict:
        """
        Process customer conversation through AI Engine.
        
        Returns:
            AI response with intent, sentiment, and generated reply
        """
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/chat",
                    json={
                        "customer_id": customer_id,
                        "customer_name": customer_name,
                        "transcript": transcript,
                        "campaign_id": campaign_id,
                        "session_id": session_id
                    }
                )
                response.raise_for_status()
                return response.json()
        except httpx.HTTPError as e:
            logger.error(f"AI Engine request failed: {e}")
            raise
    
    async def detect_intent(self, text: str) -> Dict:
        """Detect intent from text."""
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/detect-intent",
                    json={"text": text}
                )
                response.raise_for_status()
                return response.json()
        except httpx.HTTPError as e:
            logger.error(f"Intent detection failed: {e}")
            raise
    
    async def analyze_sentiment(self, text: str, language: str) -> Dict:
        """Analyze sentiment from text."""
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/analyze-sentiment",
                    json={"text": text, "language": language}
                )
                response.raise_for_status()
                return response.json()
        except httpx.HTTPError as e:
            logger.error(f"Sentiment analysis failed: {e}")
            raise
    
    async def health_check(self) -> bool:
        """Check if AI Engine is healthy."""
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(f"{self.base_url}/health")
                return response.status_code == 200
        except:
            return False


# Global instance
_ai_client: Optional[AIEngineClient] = None


def get_ai_client() -> AIEngineClient:
    """Get global AI Engine client instance."""
    global _ai_client
    if _ai_client is None:
        import os
        base_url = os.getenv("AI_ENGINE_URL", "http://localhost:8000/api/ai")
        _ai_client = AIEngineClient(base_url)
    return _ai_client
