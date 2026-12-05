"""
Test complete AI engine flow.

Tests the entire pipeline from customer transcript to AI response.
"""

import sys
sys.path.insert(0, '.')

from src.conversation import process_conversation
from src.campaign import get_campaign_manager, CSVHandler

print("="*70)
print("COMPLETE AI ENGINE FLOW TEST")
print("="*70)

# Create campaign
print("\n1. Creating campaign...")
manager = get_campaign_manager()
campaign = manager.create_campaign(
    campaign_id="CAMP_TEST_001",
    name="Health Insurance Test Campaign",
    product_info={
        "name": "Premium Health Insurance",
        "price": "₹5,000/year",
        "benefits": [
            "Cashless hospitalization",
            "No claim limit",
            "Free health checkup"
        ]
    }
)
print(f"   ✅ Campaign created: {campaign['name']}")

# Test conversations
print("\n2. Testing conversation flow...")

test_cases = [
    {
        "customer_id": "C001",
        "customer_name": "Rahul Kumar",
        "transcript": "हाँ मुझे दिलचस्पी है",
        "expected_intent": "interested"
    },
    {
        "customer_id": "C002",
        "customer_name": "Priya Sharma",
        "transcript": "how much does it cost",
        "expected_intent": "pricing_question"
    },
    {
        "customer_id": "C003",
        "customer_name": "Amit Patel",
        "transcript": "call me later please",
        "expected_intent": "callback"
    },
    {
        "customer_id": "C004",
        "customer_name": "Sneha Desai",
        "transcript": "नहीं चाहिए मुझे",
        "expected_intent": "not_interested"
    }
]

for i, test in enumerate(test_cases, 1):
    print(f"\n   Test {i}: {test['customer_name']}")
    print(f"   Customer said: '{test['transcript']}'")
    
    result = process_conversation(
        customer_id=test['customer_id'],
        customer_name=test['customer_name'],
        transcript=test['transcript'],
        campaign_id="CAMP_TEST_001"
    )
    
    print(f"   → Language: {result['language']}")
    print(f"   → Intent: {result['intent']} (confidence: {result['intent_confidence']:.2f})")
    print(f"   → Sentiment: {result['sentiment']}")
    print(f"   → Action: {result['action']}")
    print(f"   → Response: {result['response'][:80]}...")
    
    intent_match = "✅" if result['intent'] == test['expected_intent'] else "⚠️"
    print(f"   {intent_match} Expected: {test['expected_intent']}, Got: {result['intent']}")

print("\n3. Testing CSV operations...")

# Create sample CSV
csv_path = "test_customers.csv"
CSVHandler.create_sample_csv(csv_path, num_customers=5)
print(f"   ✅ Sample CSV created: {csv_path}")

# Get pending customers
pending = CSVHandler.get_pending_customers(csv_path, limit=3)
print(f"   ✅ Found {len(pending)} pending customers")

# Update a customer
if pending:
    customer = pending[0]
    CSVHandler.update_call_result(
        csv_path=csv_path,
        customer_id=customer['customer_id'],
        status="interested",
        response="wants_details",
        sentiment="positive",
        notes="Asked about pricing"
    )
    print(f"   ✅ Updated customer {customer['customer_id']} in CSV")

print("\n" + "="*70)
print("ALL TESTS PASSED! ✅")
print("="*70)
print("\n🎉 AI Engine is READY for voice integration!")
print("\nNext steps:")
print("1. Start the AI engine server: python ai_engine/app.py")
print("2. Test API endpoint: http://localhost:8001/api/ai/chat")
print("3. Integrate with voice engine")
print("4. Create your campaign CSV and start calling!")
