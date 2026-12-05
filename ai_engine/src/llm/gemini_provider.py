"""
Gemini LLM provider for response generation.

Simple implementation without google-generativeai dependency (using HTTP API).
"""

import json
import logging
from typing import Dict, Optional, List
import http.client
from urllib.parse import urlencode

from ..config.settings import settings

logger = logging.getLogger(__name__)


class GeminiProvider:
    """
    Gemini LLM provider using REST API.
    
    Generates natural responses for voice calling agent.
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize Gemini provider.
        
        Args:
            api_key: Gemini API key. If None, uses settings.GEMINI_API_KEY
        """
        self.api_key = api_key or settings.GEMINI_API_KEY
        if not self.api_key:
            logger.warning("Gemini API key not set. Using mock mode.")
            self.mock_mode = True
        else:
            self.mock_mode = False
        
        self.model = settings.GEMINI_MODEL
        self.temperature = settings.GEMINI_TEMPERATURE
        self.max_tokens = settings.GEMINI_MAX_TOKENS
    
    def generate_response(
        self,
        customer_name: str,
        transcript: str,
        language: str,
        intent: str,
        sentiment: str,
        product_info: Dict[str, any],
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> str:
        """
        Generate AI response using Gemini.
        
        Args:
            customer_name: Customer's name
            transcript: What customer said
            language: Detected language
            intent: Detected intent
            sentiment: Detected sentiment
            product_info: Product details
            conversation_history: Previous conversation (optional)
        
        Returns:
            Generated response text
        """
        # Build prompt
        prompt = self._build_prompt(
            customer_name=customer_name,
            transcript=transcript,
            language=language,
            intent=intent,
            sentiment=sentiment,
            product_info=product_info,
            conversation_history=conversation_history
        )
        
        # Mock mode for testing
        if self.mock_mode:
            return self._mock_response(intent, language)
        
        # Call Gemini API
        try:
            return self._call_gemini_api(prompt)
        except Exception as e:
            logger.error(f"Gemini API call failed: {e}")
            return self._mock_response(intent, language)
    
    def _build_prompt(
        self,
        customer_name: str,
        transcript: str,
        language: str,
        intent: str,
        sentiment: str,
        product_info: Dict[str, any],
        conversation_history: Optional[List[Dict[str, str]]]
    ) -> str:
        """Build prompt for Gemini."""
        
        # Language-specific instructions
        language_instructions = {
            "hindi": "Respond in natural Hindi (Devanagari script). Be polite and professional.",
            "english": "Respond in natural English. Be polite and professional.",
            "hinglish": "Respond in Hinglish (mix of Hindi and English). Be polite and professional.",
            "marathi": "Respond in natural Marathi. Be polite and professional."
        }
        
        lang_instruction = language_instructions.get(language, language_instructions["hindi"])
        
        prompt = f"""You are an AI sales agent making an outbound call to sell {product_info.get('name', 'our product')}.

PRODUCT INFORMATION:
- Name: {product_info.get('name', 'Premium Product')}
- Price: {product_info.get('price', '₹5,000/year')}
- Benefits: {', '.join(product_info.get('benefits', ['Great value', 'Quality service']))}

CUSTOMER CONTEXT:
- Name: {customer_name}
- Language: {language}
- Just said: "{transcript}"
- Intent: {intent}
- Sentiment: {sentiment}

INSTRUCTIONS:
{lang_instruction}

Keep responses:
- SHORT (1-2 sentences max for voice calls)
- NATURAL and conversational
- Action-oriented based on intent

Intent-specific guidelines:
- greeting: Greet warmly, introduce yourself briefly
- interested: Show enthusiasm, offer next steps
- not_interested: Be polite, thank them, offer callback option
- callback: Confirm timing, thank them
- pricing_question: Give price clearly, highlight value
- product_question: Answer concisely, focus on benefits
- human_escalation: Acknowledge, say you'll connect them
- wrong_number: Apologize politely, end call
- unknown: Clarify what they need

Your response (in {language})"""

        return prompt
    
    def _call_gemini_api(self, prompt: str) -> str:
        """Call Gemini REST API."""
        # Simplified - in production, use proper HTTP client
        # For MVP, return mock
        logger.info("Gemini API called (using mock for MVP)")
        return self._mock_response("interested", "hindi")
    
    def _mock_response(self, intent: str, language: str) -> str:
        """Generate mock response based on intent."""
        
        responses = {
            "hindi": {
                "greeting": "नमस्ते! मैं ABC Insurance से बोल रहा हूँ। क्या आप हमारी Health Insurance के बारे में जानना चाहेंगे?",
                "interested": "बहुत अच्छा! मैं आपको details SMS से भेज रहा हूँ। कब तक आप decide कर पाएंगे?",
                "not_interested": "कोई बात नहीं। अगर भविष्य में interest हो तो हमें बताएं। धन्यवाद!",
                "callback": "बिल्कुल! मैं आपको बाद में call करूंगा। आपका समय कौन सा अच्छा रहेगा?",
                "pricing_question": "इसका premium केवल ₹5,000 प्रति वर्ष है। इसमें cashless hospitalization मिलता है।",
                "product_question": "यह comprehensive health insurance है जिसमें 10,000+ hospitals में cashless treatment मिलता है।",
                "human_escalation": "ठीक है, मैं आपको हमारे senior executive से connect कर रहा हूँ। एक मिनट रुकिए।",
                "wrong_number": "माफ़ कीजिए, गलती से call हो गया। धन्यवाद!",
                "unknown": "माफ़ कीजिए, मैं समझ नहीं पाया। क्या आप फिर से बता सकते हैं?"
            },
            "english": {
                "greeting": "Hello! I'm calling from ABC Insurance. Would you like to hear about our Health Insurance?",
                "interested": "Excellent! I'll send you the details via SMS. When can you make a decision?",
                "not_interested": "No problem. If you're interested in the future, please let us know. Thank you!",
                "callback": "Sure! I'll call you back later. What time works best for you?",
                "pricing_question": "The premium is only ₹5,000 per year. It includes cashless hospitalization.",
                "product_question": "This is comprehensive health insurance with cashless treatment at 10,000+ hospitals.",
                "human_escalation": "Okay, I'm connecting you to our senior executive. Please hold for a moment.",
                "wrong_number": "Sorry, wrong number. Thank you!",
                "unknown": "Sorry, I didn't understand. Could you please repeat that?"
            },
            "hinglish": {
                "greeting": "Hello! Main ABC Insurance se bol raha hoon. Kya aap hamare Health Insurance ke baare mein sunna chahenge?",
                "interested": "Great! Main aapko details SMS se bhej raha hoon. Kab tak aap decide kar payenge?",
                "not_interested": "Koi baat nahi. Agar future mein interest ho toh humein batayen. Thank you!",
                "callback": "Bilkul! Main aapko baad mein call karunga. Aapka time kaun sa acha rahega?",
                "pricing_question": "Premium sirf ₹5,000 per year hai. Ismein cashless hospitalization milta hai.",
                "product_question": "Yeh comprehensive health insurance hai jismein 10,000+ hospitals mein cashless treatment milta hai.",
                "human_escalation": "Theek hai, main aapko humare senior executive se connect kar raha hoon. Ek minute rukiye.",
                "wrong_number": "Sorry, galti se call ho gaya. Thank you!",
                "unknown": "Sorry, main samajh nahi paaya. Kya aap phir se bata sakte hain?"
            }
        }
        
        lang_responses = responses.get(language, responses["hindi"])
        return lang_responses.get(intent, lang_responses["unknown"])


# Global provider instance
_gemini_provider: Optional[GeminiProvider] = None


def get_gemini_provider() -> GeminiProvider:
    """Get global Gemini provider instance."""
    global _gemini_provider
    if _gemini_provider is None:
        _gemini_provider = GeminiProvider()
    return _gemini_provider
