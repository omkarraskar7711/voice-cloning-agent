"""Pydantic schemas for AI Engine."""

from .request import (
    ChatRequest,
    IntentRequest,
    SentimentRequest,
    LanguageDetectionRequest,
)
from .response import (
    ChatResponse,
    IntentResponse,
    SentimentResponse,
    LanguageDetectionResponse,
    ConversationResponse,
)
from .campaign import (
    Campaign,
    CampaignConfig,
    CampaignStatus,
)
from .customer import (
    Customer,
    CustomerStatus,
    CallResult,
)

__all__ = [
    # Request models
    "ChatRequest",
    "IntentRequest",
    "SentimentRequest",
    "LanguageDetectionRequest",
    # Response models
    "ChatResponse",
    "IntentResponse",
    "SentimentResponse",
    "LanguageDetectionResponse",
    "ConversationResponse",
    # Campaign models
    "Campaign",
    "CampaignConfig",
    "CampaignStatus",
    # Customer models
    "Customer",
    "CustomerStatus",
    "CallResult",
]
