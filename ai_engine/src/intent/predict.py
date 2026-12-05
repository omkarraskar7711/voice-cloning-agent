"""
Intent prediction service for conversation intent classification.

Loads the conversation_intent.joblib model and provides prediction capabilities.
"""

import joblib
import logging
from pathlib import Path
from typing import Dict, Optional, Tuple
import numpy as np

from ..config.settings import settings

logger = logging.getLogger(__name__)


class IntentPredictor:
    """
    Conversation intent prediction service.
    
    Predicts one of 9 conversation intents:
    - greeting
    - interested
    - not_interested
    - callback
    - pricing_question
    - product_question
    - human_escalation
    - wrong_number
    - unknown
    """
    
    def __init__(self, model_path: Optional[Path] = None):
        """
        Initialize intent predictor.
        
        Args:
            model_path: Path to the intent model. If None, uses default from settings.
        """
        self.model_path = model_path or settings.CONVERSATION_INTENT_MODEL
        self.model = None
        self._load_model()
    
    def _load_model(self):
        """Load the conversation intent model."""
        try:
            if not self.model_path.exists():
                raise FileNotFoundError(
                    f"Intent model not found: {self.model_path}\n"
                    "Please train the model first using: "
                    "python ai_engine/training/train_conversation_intent.py"
                )
            
            self.model = joblib.load(self.model_path)
            logger.info(f"Intent model loaded from {self.model_path}")
            
            # Verify model has expected attributes
            if not hasattr(self.model, 'predict') or not hasattr(self.model, 'predict_proba'):
                raise ValueError("Loaded model does not have required prediction methods")
            
            # Log available classes
            if hasattr(self.model, 'classes_'):
                logger.info(f"Model classes: {list(self.model.classes_)}")
            
        except Exception as e:
            logger.error(f"Failed to load intent model: {e}")
            raise
    
    def predict(
        self,
        text: str,
        return_probabilities: bool = False
    ) -> Dict[str, any]:
        """
        Predict intent from text.
        
        Args:
            text: Input text to classify
            return_probabilities: Whether to return all class probabilities
        
        Returns:
            Dictionary with:
                - intent: Predicted intent
                - confidence: Prediction confidence (0-1)
                - all_probabilities: Dict of all class probabilities (if requested)
        
        Raises:
            ValueError: If text is empty or invalid
        """
        # Validate input
        if not text or not text.strip():
            raise ValueError("Text cannot be empty")
        
        # Normalize text
        text = text.strip()
        
        try:
            # Predict
            intent = self.model.predict([text])[0]
            probabilities = self.model.predict_proba([text])[0]
            confidence = float(np.max(probabilities))
            
            result = {
                "intent": str(intent),
                "confidence": confidence
            }
            
            # Add all probabilities if requested
            if return_probabilities and hasattr(self.model, 'classes_'):
                all_probs = {
                    str(cls): float(prob)
                    for cls, prob in zip(self.model.classes_, probabilities)
                }
                result["all_probabilities"] = dict(
                    sorted(all_probs.items(), key=lambda x: x[1], reverse=True)
                )
            
            return result
            
        except Exception as e:
            logger.error(f"Intent prediction failed for text '{text}': {e}")
            # Return unknown intent on failure
            return {
                "intent": "unknown",
                "confidence": 0.0,
                "error": str(e)
            }
    
    def predict_batch(
        self,
        texts: list[str],
        return_probabilities: bool = False
    ) -> list[Dict[str, any]]:
        """
        Predict intents for multiple texts.
        
        Args:
            texts: List of texts to classify
            return_probabilities: Whether to return all class probabilities
        
        Returns:
            List of prediction dictionaries
        """
        return [
            self.predict(text, return_probabilities=return_probabilities)
            for text in texts
        ]
    
    def is_high_confidence(self, confidence: float) -> bool:
        """Check if prediction confidence is high."""
        return confidence >= settings.CONFIDENCE_THRESHOLD_HIGH
    
    def is_low_confidence(self, confidence: float) -> bool:
        """Check if prediction confidence is low."""
        return confidence < settings.CONFIDENCE_THRESHOLD_LOW
    
    def get_confidence_level(self, confidence: float) -> str:
        """
        Get confidence level as string.
        
        Returns:
            "high", "medium", or "low"
        """
        if self.is_high_confidence(confidence):
            return "high"
        elif self.is_low_confidence(confidence):
            return "low"
        else:
            return "medium"


# Global predictor instance (singleton pattern)
_intent_predictor: Optional[IntentPredictor] = None


def get_intent_predictor() -> IntentPredictor:
    """
    Get global intent predictor instance.
    
    Uses singleton pattern to avoid reloading model multiple times.
    """
    global _intent_predictor
    if _intent_predictor is None:
        _intent_predictor = IntentPredictor()
    return _intent_predictor


def predict_intent(text: str, language: Optional[str] = None) -> Dict[str, any]:
    """
    Convenience function for intent prediction.
    
    Args:
        text: Text to classify
        language: Language hint (not used by model but kept for API compatibility)
    
    Returns:
        Prediction dictionary with intent and confidence
    """
    predictor = get_intent_predictor()
    return predictor.predict(text, return_probabilities=True)
