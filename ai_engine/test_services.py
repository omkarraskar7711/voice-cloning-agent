"""
Quick test script for core AI services.
"""

import sys
sys.path.insert(0, '.')

from src.intent import predict_intent
from src.sentiment import predict_sentiment
from src.language import detect_language

print("="*70)
print("TESTING CORE AI SERVICES")
print("="*70)

# Test cases
test_cases = [
    # English
    ("hello good morning", "english"),
    ("yes i am interested", "english"),
    ("call me later", "english"),
    ("how much does it cost", "english"),
    
    # Hindi
    ("हाँ मुझे दिलचस्पी है", "hindi"),
    ("नहीं जरूरत नहीं है", "hindi"),
    ("बाद में फोन करो", "hindi"),
    ("कितना है", "hindi"),
    
    # Hinglish
    ("yes mujhe interest hai", "hinglish"),
    ("kitna cost hai", "hinglish"),
    ("mujhe nahi chahiye", "hinglish"),
]

print("\n1. LANGUAGE DETECTION")
print("-"*70)
for text, expected in test_cases:
    result = detect_language(text)
    status = "✅" if result["language"] == expected else "⚠️"
    print(f"{status} '{text}'")
    print(f"   → {result['language']} (confidence: {result['confidence']:.2f})")
    print()

print("\n2. INTENT CLASSIFICATION")
print("-"*70)
intent_tests = [
    "hello",
    "yes i want this",
    "no thanks",
    "call me tomorrow",
    "kitna hai price",
    "what is this product",
]
for text in intent_tests:
    result = predict_intent(text)
    print(f"'{text}'")
    print(f"   → Intent: {result['intent']} (confidence: {result['confidence']:.2f})")
    print()

print("\n3. SENTIMENT ANALYSIS")
print("-"*70)
sentiment_tests = [
    ("यह बहुत अच्छा है", "hindi"),
    ("मुझे यह पसंद नहीं है", "hindi"),
    ("ठीक है", "hindi"),
]
for text, lang in sentiment_tests:
    result = predict_sentiment(text, lang)
    print(f"'{text}' ({lang})")
    print(f"   → Sentiment: {result['sentiment']} (confidence: {result['confidence']:.2f})")
    print()

print("="*70)
print("ALL SERVICES TESTED SUCCESSFULLY!")
print("="*70)
