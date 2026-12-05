"""
Main conversation engine - orchestrates all AI components.

This is the core intelligence layer that processes customer messages.
"""

import logging
from typing import Dict, Optional, List
from datetime import datetime, timedelta

from ..intent import get_intent_predictor
from ..sentiment import get_sentiment_analyzer
from ..language import get_language_detector
from ..llm import get_gemini_provider
from ..campaign import get_campaign_manager

logger = logging.getLogger(__name__)


class ConversationEngine:
    """
    Main AI conversation engine.
    
    Orchestrates: Language Detection → Intent → Sentiment → LLM → Response
    """
    
    def __init__(self):
        """Initialize conversation engine."""
        self.intent_predictor = get_intent_predictor()
        self.sentiment_analyzer = get_sentiment_analyzer()
        self.language_detector = get_language_detector()
        self.llm_provider = get_gemini_provider()
        self.campaign_manager = get_campaign_manager()
        
        logger.info("Conversation engine initialized")
    
    def process(
        self,
        customer_id: str,
        customer_name: str,
        transcript: str,
        campaign_id: Optional[str] = None,
        session_id: Optional[str] = None
    ) -> Dict:
        """
        Process customer message through complete AI pipeline.
        
        Args:
            customer_id: Customer identifier
            customer_name: Customer's name
            transcript: What customer said
            campaign_id: Campaign ID (optional)
            session_id: Session ID (optional)
        
        Returns:
            Complete conversation response dictionary
        """
        try:
            # Step 1: Detect Language
            lang_result = self.language_detector.detect(transcript)
            language = lang_result["language"]
            
            logger.info(f"[{customer_id}] Language: {language}")
            
            # Step 2: Classify Intent
            intent_result = self.intent_predictor.predict(transcript, return_probabilities=True)
            intent = intent_result["intent"]
            intent_confidence = intent_result["confidence"]
            
            logger.info(f"[{customer_id}] Intent: {intent} ({intent_confidence:.2f})")
            
            # Step 3: Analyze Sentiment (if supported)
            sentiment = "neutral"
            sentiment_confidence = 0.0
            
            sentiment_lang = self.language_detector.get_language_for_sentiment(transcript)
            if sentiment_lang:
                try:
                    sentiment_result = self.sentiment_analyzer.predict(transcript, sentiment_lang)
                    sentiment = sentiment_result["sentiment"]
                    sentiment_confidence = sentiment_result["confidence"]
                    logger.info(f"[{customer_id}] Sentiment: {sentiment} ({sentiment_confidence:.2f})")
                except Exception as e:
                    logger.warning(f"Sentiment analysis failed: {e}")
            
            # Step 4: Get product info
            product_info = self.campaign_manager.get_product_info(campaign_id)
            
            # Step 5: Generate response with LLM
            response_text = self.llm_provider.generate_response(
                customer_name=customer_name,
                transcript=transcript,
                language=language,
                intent=intent,
                sentiment=sentiment,
                product_info=product_info,
                conversation_history=None  # Simplified for MVP
            )
            
            logger.info(f"[{customer_id}] Generated response: {response_text[:50]}...")
            
            # Step 6: Identify action
            action, callback_time, human_escalation = self._identify_action(
                intent,
                intent_confidence
            )
            
            # Build response
            response = {
                "customer_id": customer_id,
                "session_id": session_id or f"session_{customer_id}_{datetime.now().timestamp()}",
                "transcript": transcript,
                "language": language,
                "intent": intent,
                "sentiment": sentiment,
                "intent_confidence": intent_confidence,
                "sentiment_confidence": sentiment_confidence,
                "response": response_text,
                "action": action,
                "human_escalation": human_escalation,
                "callback_time": callback_time,
                "knowledge_sources": [],
                "metadata": {
                    "timestamp": datetime.now().isoformat(),
                    "campaign_id": campaign_id
                }
            }
            
            return response
            
        except Exception as e:
            logger.error(f"Conversation processing failed for {customer_id}: {e}")
            # Return error response
            return self._error_response(customer_id, session_id, transcript, str(e))
    
    def _identify_action(
        self,
        intent: str,
        confidence: float
    ) -> tuple:
        """
        Identify action based on intent.
        
        Returns:
            (action, callback_time, human_escalation)
        """
        # Map intent to action
        action_map = {
            "greeting": "continue_conversation",
            "interested": "mark_interested",
            "not_interested": "mark_not_interested",
            "callback": "schedule_callback",
            "pricing_question": "answer_question",
            "product_question": "answer_question",
            "human_escalation": "human_escalation",
            "wrong_number": "end_call",
            "unknown": "continue_conversation"
        }
        
        action = action_map.get(intent, "continue_conversation")
        
        # Determine callback time (if callback intent)
        callback_time = None
        if intent == "callback":
            # Default: 24 hours from now
            callback_time = (datetime.now() + timedelta(hours=24)).isoformat()
        
        # Determine human escalation
        human_escalation = (intent == "human_escalation")
        
        # Also escalate if low confidence
        if confidence < 0.35 and intent not in ["greeting", "unknown"]:
            human_escalation = True
            action = "human_escalation"
        
        return action, callback_time, human_escalation
    
    def _error_response(
        self,
        customer_id: str,
        session_id: Optional[str],
        transcript: str,
        error: str
    ) -> Dict:
        """Generate error response."""
        return {
            "customer_id": customer_id,
            "session_id": session_id or f"session_{customer_id}",
            "transcript": transcript,
            "language": "hindi",
            "intent": "unknown",
            "sentiment": "neutral",
            "intent_confidence": 0.0,
            "sentiment_confidence": 0.0,
            "response": "क्षमा करें, मुझे technical समस्या हो रही है। क्या आप थोड़ी देर बाद बात कर सकते हैं?",
            "action": "human_escalation",
            "human_escalation": True,
            "callback_time": None,
            "knowledge_sources": [],
            "metadata": {
                "error": error,
                "timestamp": datetime.now().isoformat()
            }
        }


# Global engine instance
_conversation_engine: Optional[ConversationEngine] = None


def get_conversation_engine() -> ConversationEngine:
    """Get global conversation engine instance."""
    global _conversation_engine
    if _conversation_engine is None:
        _conversation_engine = ConversationEngine()
    return _conversation_engine


def process_conversation(
    customer_id: str,
    customer_name: str,
    transcript: str,
    campaign_id: Optional[str] = None,
    session_id: Optional[str] = None
) -> Dict:
    """
    Convenience function for processing conversations.
    
    Args:
        customer_id: Customer ID
        customer_name: Customer name
        transcript: What customer said
        campaign_id: Campaign ID (optional)
        session_id: Session ID (optional)
    
    Returns:
        Conversation response dictionary
    """
    engine = get_conversation_engine()
    return engine.process(
        customer_id=customer_id,
        customer_name=customer_name,
        transcript=transcript,
        campaign_id=campaign_id,
        session_id=session_id
    )
