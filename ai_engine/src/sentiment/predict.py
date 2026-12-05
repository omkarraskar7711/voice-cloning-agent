"""
Sentiment analysis service.

Loads sentiment models for Hindi and Marathi and provides prediction capabilities.
"""

from pathlib import Path
from typing import Dict, Optional
import joblib
import logging

from ..config.settings import settings

logger = logging.getLogger(__name__)

AI_ENGINE_DIR = Path(__file__).resolve().parents[2]
MODEL_PATHS = {
    "hindi": AI_ENGINE_DIR / "models" / "sentiment_hindi.joblib",
    "marathi": AI_ENGINE_DIR / "models" / "sentiment_marathi.joblib",
}
_MODEL_CACHE = {}


class SentimentAnalyzer:
    """
    Sentiment analysis service for Hindi and Marathi.
    
    Predicts: positive, negative, or neutral sentiment
    """
    
    def __init__(self):
        """Initialize sentiment analyzer."""
        self.model_cache = {}
    
    def _load_model(self, language: str):
        """
        Load sentiment model for language.
        
        Args:
            language: Language (hindi/hi or marathi/mr)
        """
        # Normalize language
        language = language.strip().lower()
        aliases = {"hi": "hindi", "mr": "marathi"}
        language = aliases.get(language, language)
        
        # Check if supported
        if language not in MODEL_PATHS:
            raise ValueError(
                f"Language '{language}' not supported for sentiment analysis. "
                f"Supported: hindi, marathi"
            )
        
        # Load model if not cached
        if language not in self.model_cache:
            model_path = MODEL_PATHS[language]
            if not model_path.exists():
                raise FileNotFoundError(f"Model not found: {model_path}")
            
            self.model_cache[language] = joblib.load(model_path)
            logger.info(f"Sentiment model loaded for {language}: {model_path}")
        
        return self.model_cache[language]
    
    def predict(self, text: str, language: str) -> Dict[str, any]:
        """
        Predict sentiment from text.
        
        Args:
            text: Input text
            language: Language (hindi/marathi)
        
        Returns:
            Dictionary with:
                - sentiment: Predicted sentiment (positive/negative/neutral)
                - confidence: Prediction confidence (0-1)
                - language: Language used for prediction
        
        Raises:
            ValueError: If text is empty or language not supported
        """
        # Validate input
        if not text or not text.strip():
            raise ValueError("Text cannot be empty")
        
        text = text.strip()
        
        # Normalize language
        language = language.strip().lower()
        aliases = {"hi": "hindi", "mr": "marathi"}
        language = aliases.get(language, language)
        
        try:
            # Load model
            model = self._load_model(language)
            
            # Predict
            label = model.predict([text])[0]
            confidence = float(max(model.predict_proba([text])[0]))
            
            return {
                "sentiment": str(label).lower(),
                "confidence": confidence,
                "language": language
            }
            
        except Exception as e:
            logger.error(f"Sentiment prediction failed for '{text}' ({language}): {e}")
            return {
                "sentiment": "neutral",
                "confidence": 0.0,
                "language": language,
                "error": str(e)
            }


# Global analyzer instance
_sentiment_analyzer: Optional[SentimentAnalyzer] = None


def get_sentiment_analyzer() -> SentimentAnalyzer:
    """
    Get global sentiment analyzer instance.
    
    Uses singleton pattern.
    """
    global _sentiment_analyzer
    if _sentiment_analyzer is None:
        _sentiment_analyzer = SentimentAnalyzer()
    return _sentiment_analyzer


def predict_sentiment(text: str, language: str) -> Dict[str, any]:
    """
    Convenience function for sentiment prediction.
    
    Args:
        text: Text to analyze
        language: Language (hindi/marathi)
    
    Returns:
        Prediction dictionary with sentiment, confidence, and language
    """
    analyzer = get_sentiment_analyzer()
    return analyzer.predict(text, language)