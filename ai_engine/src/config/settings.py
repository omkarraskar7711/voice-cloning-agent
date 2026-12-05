"""
AI Engine configuration settings.

Simple configuration without pydantic dependency.
"""

import os
from pathlib import Path
from typing import Optional


class Settings:
    """AI Engine settings."""
    
    # Paths
    BASE_DIR: Path = Path(__file__).resolve().parents[2]
    MODELS_DIR: Path = BASE_DIR / "models"
    DATASETS_DIR: Path = BASE_DIR / "datasets"
    
    # Model paths
    CONVERSATION_INTENT_MODEL: Path = MODELS_DIR / "conversation_intent.joblib"
    SENTIMENT_HINDI_MODEL: Path = MODELS_DIR / "sentiment_hindi.joblib"
    SENTIMENT_MARATHI_MODEL: Path = MODELS_DIR / "sentiment_marathi.joblib"
    
    # Gemini configuration
    GEMINI_API_KEY: Optional[str] = os.getenv("GEMINI_API_KEY")
    GEMINI_MODEL: str = "gemini-1.5-flash"
    GEMINI_TEMPERATURE: float = 0.7
    GEMINI_MAX_TOKENS: int = 500
    
    # RAG configuration (not used in MVP)
    CHROMA_PERSIST_DIR: Path = BASE_DIR / "knowledge_base" / "chromadb"
    EMBEDDING_MODEL: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    RAG_TOP_K: int = 3
    RAG_RELEVANCE_THRESHOLD: float = 0.5
    
    # Conversation settings
    MAX_CONVERSATION_HISTORY: int = 10
    CONFIDENCE_THRESHOLD_HIGH: float = 0.7
    CONFIDENCE_THRESHOLD_LOW: float = 0.35
    
    # Language settings
    SUPPORTED_LANGUAGES: list = ["english", "hindi", "marathi", "hinglish"]
    DEFAULT_LANGUAGE: str = "hindi"
    
    # Call settings
    MAX_CALL_DURATION_SECONDS: int = 300  # 5 minutes
    MAX_RETRY_ATTEMPTS: int = 3
    RETRY_INTERVAL_HOURS: int = 24


# Global settings instance
settings = Settings()

# Create necessary directories
settings.MODELS_DIR.mkdir(parents=True, exist_ok=True)
settings.CHROMA_PERSIST_DIR.mkdir(parents=True, exist_ok=True)
