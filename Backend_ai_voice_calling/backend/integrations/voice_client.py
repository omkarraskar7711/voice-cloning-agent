"""
Voice Engine Client for Backend.

Provides methods to initiate calls via Voice Engine.
"""

import logging
import httpx
from typing import Dict, Optional

logger = logging.getLogger(__name__)


class VoiceEngineClient:
    """Client for Voice Engine integration."""
    
    def __init__(self, base_url: str = "http://localhost:8000/api/voice"):
        """
        Initialize Voice Engine client.
        
        Args:
            base_url: Voice Engine base URL
        """
        self.base_url = base_url.rstrip("/")
        self.timeout = 60.0
    
    async def initiate_call(
        self,
        agent_number: str,
        customer_number: str,
        status_callback_url: Optional[str] = None,
        record: bool = True
    ) -> Dict:
        """
        Initiate an outbound call via Voice Engine.
        
        Returns:
            Call initiation result with call_sid
        """
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/call/initiate",
                    json={
                        "agent_number": agent_number,
                        "customer_number": customer_number,
                        "status_callback_url": status_callback_url,
                        "record": record
                    }
                )
                response.raise_for_status()
                return response.json()
        except httpx.HTTPError as e:
            logger.error(f"Call initiation failed: {e}")
            raise
    
    async def health_check(self) -> bool:
        """Check if Voice Engine is healthy."""
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(f"{self.base_url}/health")
                return response.status_code == 200
        except:
            return False


# Global instance
_voice_client: Optional[VoiceEngineClient] = None


def get_voice_client() -> VoiceEngineClient:
    """Get global Voice Engine client instance."""
    global _voice_client
    if _voice_client is None:
        import os
        base_url = os.getenv("VOICE_ENGINE_URL", "http://localhost:8000/api/voice")
        _voice_client = VoiceEngineClient(base_url)
    return _voice_client
