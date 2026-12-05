"""
Language detection service.

Simple script-based detection for English, Hindi, Marathi, Hinglish.
"""

import re
import logging
from typing import Dict, Optional

from ..config.settings import settings

logger = logging.getLogger(__name__)


class LanguageDetector:
    """
    Language detection service for multilingual voice calling agent.
    
    Supports: English, Hindi, Marathi, and Hinglish (code-mixed)
    """
    
    def __init__(self):
        """Initialize language detector."""
        self.supported_languages = settings.SUPPORTED_LANGUAGES
        self.default_language = settings.DEFAULT_LANGUAGE
    
    def detect(self, text: str) -> Dict[str, any]:
        """
        Detect language from text using script-based heuristics.
        
        Args:
            text: Input text
        
        Returns:
            Dictionary with:
                - language: Detected language (english/hindi/marathi/hinglish/unknown)
                - confidence: Detection confidence (0-1)
                - supported: Whether language is supported
        """
        # Validate input
        if not text or not text.strip():
            return {
                "language": "unknown",
                "confidence": 0.0,
                "supported": False
            }
        
        text = text.strip()
        
        try:
            # Check for Devanagari script (Hindi/Marathi)
            devanagari_chars = len(re.findall(r'[\u0900-\u097F]', text))
            # Check for Latin script (English)
            latin_chars = len(re.findall(r'[a-zA-Z]', text))
            total_chars = len(re.findall(r'[\u0900-\u097F a-zA-Z]', text))
            
            if total_chars == 0:
                return {
                    "language": "unknown",
                    "confidence": 0.0,
                    "supported": False
                }
            
            devanagari_ratio = devanagari_chars / total_chars if total_chars > 0 else 0
            latin_ratio = latin_chars / total_chars if total_chars > 0 else 0
            
            # Code-mixed (Hinglish) detection
            if devanagari_ratio > 0.2 and latin_ratio > 0.2:
                return {
                    "language": "hinglish",
                    "confidence": 0.80,
                    "supported": True
                }
            
            # Mostly Devanagari
            if devanagari_ratio > 0.7:
                # Check for Marathi-specific patterns
                marathi_patterns = r'(आहे|आहेत|होता|होती|आहेस|नाही|का\s|ना\s)'
                if re.search(marathi_patterns, text):
                    return {
                        "language": "marathi",
                        "confidence": 0.75,
                        "supported": True
                    }
                else:
                    return {
                        "language": "hindi",
                        "confidence": 0.80,
                        "supported": True
                    }
            
            # Mostly Latin
            if latin_ratio > 0.7:
                return {
                    "language": "english",
                    "confidence": 0.85,
                    "supported": True
                }
            
            # Mixed but more Devanagari
            if devanagari_ratio > latin_ratio:
                return {
                    "language": "hinglish",
                    "confidence": 0.65,
                    "supported": True
                }
            
            # Mixed but more Latin
            if latin_ratio > devanagari_ratio:
                return {
                    "language": "english",
                    "confidence": 0.65,
                    "supported": True
                }
            
            # Default
            return {
                "language": self.default_language,
                "confidence": 0.50,
                "supported": True
            }
        
        except Exception as e:
            logger.error(f"Language detection failed for text '{text}': {e}")
            return {
                "language": self.default_language,
                "confidence": 0.50,
                "supported": True
            }
    
    def is_hindi(self, text: str) -> bool:
        """Check if text is Hindi."""
        result = self.detect(text)
        return result["language"] == "hindi"
    
    def is_english(self, text: str) -> bool:
        """Check if text is English."""
        result = self.detect(text)
        return result["language"] == "english"
    
    def is_hinglish(self, text: str) -> bool:
        """Check if text is Hinglish (code-mixed)."""
        result = self.detect(text)
        return result["language"] == "hinglish"
    
    def is_marathi(self, text: str) -> bool:
        """Check if text is Marathi."""
        result = self.detect(text)
        return result["language"] == "marathi"
    
    def is_supported(self, text: str) -> bool:
        """Check if detected language is supported."""
        result = self.detect(text)
        return result["supported"]
    
    def get_language_for_sentiment(self, text: str) -> Optional[str]:
        """
        Get language for sentiment analysis.
        
        Only Hindi and Marathi sentiment models are available.
        Returns None if sentiment analysis is not supported for the detected language.
        """
        result = self.detect(text)
        language = result["language"]
        
        # Map to sentiment model languages
        if language in ["hindi", "hinglish"]:
            return "hindi"
        elif language == "marathi":
            return "marathi"
        else:
            return None


# Global detector instance
_language_detector: Optional[LanguageDetector] = None


def get_language_detector() -> LanguageDetector:
    """
    Get global language detector instance.
    
    Uses singleton pattern.
    """
    global _language_detector
    if _language_detector is None:
        _language_detector = LanguageDetector()
    return _language_detector


def detect_language(text: str) -> Dict[str, any]:
    """
    Convenience function for language detection.
    
    Args:
        text: Text to detect language from
    
    Returns:
        Detection dictionary with language, confidence, and supported flag
    """
    detector = get_language_detector()
    return detector.detect(text)
