"""Mock LLM provider for testing."""

from typing import Dict, List, Optional


class MockLLMProvider:
    """Mock LLM for testing without API calls."""
    
    def generate_response(self, **kwargs) -> str:
        """Return mock response."""
        intent = kwargs.get('intent', 'unknown')
        language = kwargs.get('language', 'hindi')
        
        responses = {
            "hindi": f"[Mock Response for {intent}] नमस्ते! यह एक test response है।",
            "english": f"[Mock Response for {intent}] Hello! This is a test response.",
        }
        
        return responses.get(language, responses["hindi"])
