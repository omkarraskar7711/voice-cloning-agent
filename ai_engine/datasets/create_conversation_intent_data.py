"""
Create synthetic conversation intent training data for voice calling agent.

Generates training examples for 9 conversation intents:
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

import pandas as pd
import random
from pathlib import Path

# Base templates for each intent in English, Hindi, and Hinglish
INTENT_TEMPLATES = {
    "greeting": {
        "english": [
            "hello", "hi", "good morning", "good afternoon", "good evening",
            "hey there", "hi there", "hello who is this", "yes hello",
            "who's calling", "yes speaking", "this is {name}", "yeah hi",
            "hello yes", "good day", "greetings", "hi how are you",
        ],
        "hindi": [
            "नमस्ते", "हेलो", "जी बोलिए", "हाँ बोलो", "कौन बोल रहा है",
            "जी नमस्कार", "हाँ", "बोलिए", "सुप्रभात", "शुभ संध्या",
            "हाँ मैं बोल रहा हूँ", "कौन है", "जी सुनिए",
        ],
        "hinglish": [
            "hello ji", "hi bolo", "haan who is this", "yes namaste",
            "good morning ji", "hello kaun hai", "hi boliye", "yes hello",
        ],
    },
    
    "interested": {
        "english": [
            "yes i am interested", "sounds good", "that sounds interesting",
            "i would like to know more", "tell me more about this",
            "yes please send me details", "i want this", "this looks good",
            "i am interested in buying", "yes i want to purchase",
            "that's exactly what i need", "this could work for me",
            "i like this product", "count me in", "yes let's proceed",
            "i would like to buy", "how can i get this", "when can i get it",
            "i want to sign up", "yes enroll me", "perfect i'll take it",
        ],
        "hindi": [
            "हाँ मुझे दिलचस्पी है", "अच्छा लग रहा है", "यह अच्छा है",
            "और बताइए इसके बारे में", "हाँ मुझे चाहिए", "मुझे यह चाहिए",
            "कैसे मिलेगा यह", "मैं खरीदना चाहता हूँ", "हाँ भेज दीजिए details",
            "perfect है", "मुझे लेना है", "कब मिल जाएगा",
            "हाँ interest है", "यह काम का है", "मुझे लगता है यह अच्छा है",
        ],
        "hinglish": [
            "yes mujhe interest hai", "sounds good hai", "haan batao details",
            "mujhe chahiye yeh", "yes i want yeh product", "perfect hai",
            "main kharidna chahta hoon", "yes send details", "good hai yeh",
            "mujhe lena hai", "interested hoon main", "haan proceed karo",
        ],
    },
    
    "not_interested": {
        "english": [
            "not interested", "no thanks", "i don't want this",
            "not now", "maybe later", "i am not interested",
            "no thank you", "don't call me again", "remove my number",
            "not required", "i don't need this", "no i am fine",
            "already have one", "not looking for this", "don't want",
            "please stop calling", "not interested at all", "no way",
            "i am not buying", "waste of time", "not for me",
        ],
        "hindi": [
            "नहीं चाहिए", "रुचि नहीं है", "मुझे नहीं चाहिए",
            "अभी नहीं", "बाद में देखेंगे", "धन्यवाद नहीं चाहिए",
            "मत फोन करो", "मेरा नंबर हटा दो", "जरूरत नहीं है",
            "नहीं मेरे पास है", "नहीं मुझे ठीक है", "बिल्कुल नहीं",
            "व्यर्थ है", "देखेंगे बाद में", "फिलहाल नहीं",
        ],
        "hinglish": [
            "no thanks", "mujhe nahi chahiye", "not interested hoon",
            "nahi abhi nahi", "not required hai", "already hai mere paas",
            "don't call karo", "number remove karo", "nahi ji",
            "waste hai time ka", "not for me", "nahi chahiye bilkul",
        ],
    },
    
    "callback": {
        "english": [
            "call me later", "can you call back", "please call after some time",
            "i am busy now call later", "call me tomorrow", "call me in evening",
            "not free now call back", "call me after 2 hours",
            "can we talk later", "i'll call you back", "busy right now",
            "call me next week", "not available now", "in a meeting call later",
            "driving right now call later", "call back in 10 minutes",
        ],
        "hindi": [
            "बाद में फोन करो", "अभी busy हूँ", "थोड़ी देर बाद call करो",
            "कल फोन करना", "शाम को call करो", "अभी free नहीं हूँ",
            "2 घंटे बाद फोन करना", "मैं busy हूँ अभी", "बाद में बात करते हैं",
            "meeting में हूँ बाद में call करो", "अगले हफ्ते फोन करो",
            "driving कर रहा हूँ बाद में बोलता हूँ",
        ],
        "hinglish": [
            "call later karo", "abhi busy hoon", "evening ko call karo",
            "kal phone karna", "thodi der baad baat karte hain",
            "not free abhi", "call back karo please", "busy hoon right now",
            "meeting mein hoon call later", "2 ghante baad call karo",
        ],
    },
    
    "pricing_question": {
        "english": [
            "how much does it cost", "what is the price", "tell me the cost",
            "what's the pricing", "how much is it", "cost kya hai",
            "is there any discount", "what are the charges",
            "can you tell me the price", "kitna hai", "price batao",
            "how much do i need to pay", "what's the total cost",
            "any offers available", "is it expensive", "affordable hai",
        ],
        "hindi": [
            "कितना है", "price क्या है", "cost बताओ",
            "कितने में मिलेगा", "खर्चा कितना है", "दाम क्या है",
            "discount है क्या", "कितना खर्च आएगा", "rate क्या है",
            "कितने पैसे लगेंगे", "सस्ता है या महंगा",
        ],
        "hinglish": [
            "kitna cost hai", "price kya hai", "how much hai",
            "kitne mein milega", "kharcha kitna hoga", "discount hai kya",
            "cost batao", "kitna paisa lagega", "affordable hai kya",
        ],
    },
    
    "product_question": {
        "english": [
            "what is this product", "tell me about this", "what are the features",
            "how does it work", "what do i get", "can you explain",
            "what are the benefits", "is this good", "details please",
            "what exactly is this", "how will this help me",
            "what's included", "any warranty", "is it reliable",
            "tell me more about features", "what makes it special",
        ],
        "hindi": [
            "यह क्या है", "इसके बारे में बताओ", "features क्या हैं",
            "कैसे काम करता है", "मुझे क्या मिलेगा", "समझाओ इसे",
            "फायदे क्या हैं", "अच्छा है क्या", "detail में बताओ",
            "warranty है क्या", "यह कैसे help करेगा",
        ],
        "hinglish": [
            "yeh kya hai", "features kya hain", "batao iske baare mein",
            "kaise work karta hai", "benefits kya hain", "detail mein batao",
            "good hai kya", "mujhe kya milega", "explain karo please",
        ],
    },
    
    "human_escalation": {
        "english": [
            "let me talk to someone else", "can i speak to a person",
            "i want to talk to your manager", "connect me to a human",
            "is there a real person", "i need human assistance",
            "transfer to agent", "can i talk to supervisor",
            "this is not helping connect me to someone", "human support please",
            "i want to speak to a representative",
        ],
        "hindi": [
            "किसी और से बात करनी है", "मुझे आपके manager से बात करनी है",
            "कोई person है क्या", "human से connect करो",
            "agent से बात कराओ", "किसी insaan से बात करो",
            "supervisor से connect करो",
        ],
        "hinglish": [
            "kisi aur se baat karni hai", "manager se connect karo",
            "human chahiye mujhe", "real person se baat karni hai",
            "agent se baat karao", "supervisor se connect karo please",
        ],
    },
    
    "wrong_number": {
        "english": [
            "wrong number", "you called the wrong person",
            "i think you have the wrong number", "who are you looking for",
            "this is not the right person", "you got the wrong number",
            "i am not interested who gave you my number",
            "how did you get my number", "wrong person",
            "i didn't ask for this call", "i don't know you",
        ],
        "hindi": [
            "गलत नंबर है", "आपने गलत व्यक्ति को call किया",
            "यह सही नंबर नहीं है", "मेरा नंबर किसने दिया",
            "गलत आदमी है मैं", "मैंने call नहीं मांगा",
            "मैं नहीं जानता आपको",
        ],
        "hinglish": [
            "wrong number hai", "galat aadmi ko call kiya",
            "yeh right person nahi hai", "kisne diya mera number",
            "wrong hai yeh", "i don't know you",
        ],
    },
    
    "unknown": {
        "english": [
            "what", "huh", "i don't understand", "sorry what did you say",
            "can you repeat", "i didn't get that", "unclear",
            "pardon", "say that again", "what are you saying",
            "i can't hear you", "speak clearly", "volume low hai",
        ],
        "hindi": [
            "क्या", "समझ नहीं आया", "फिर से बोलो",
            "सुनाई नहीं दे रहा", "clearly बोलो", "repeat करो",
            "क्या कह रहे हो", "volume kam hai",
        ],
        "hinglish": [
            "kya", "samajh nahi aaya", "repeat karo",
            "clearly bolo", "what bola", "sunai nahi diya",
        ],
    },
}


def generate_augmented_examples(template, intent, language, num_augment=5):
    """Generate augmented variations of a template."""
    examples = []
    
    # Add original template
    examples.append({
        "text": template,
        "intent": intent,
        "language": language
    })
    
    # Simple augmentation: variations with common additions
    if num_augment > 0:
        additions = ["", " please", " ji", " sir", " madam", " actually", " really"]
        random_additions = random.sample(additions, min(num_augment, len(additions)))
        
        for addition in random_additions:
            augmented = (template + addition).strip()
            if augmented != template:
                examples.append({
                    "text": augmented,
                    "intent": intent,
                    "language": language
                })
    
    return examples


def create_conversation_intent_dataset():
    """Create training dataset for conversation intents."""
    
    all_examples = []
    
    # Generate examples for each intent
    for intent, languages in INTENT_TEMPLATES.items():
        for language, templates in languages.items():
            for template in templates:
                # Add base example
                examples = generate_augmented_examples(
                    template, 
                    intent, 
                    language,
                    num_augment=2  # Keep dataset manageable
                )
                all_examples.extend(examples)
    
    # Create DataFrame
    df = pd.DataFrame(all_examples)
    
    # Shuffle
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    
    # Split into train, validation, test (70-15-15)
    n = len(df)
    train_end = int(0.7 * n)
    val_end = int(0.85 * n)
    
    train_df = df[:train_end]
    val_df = df[train_end:val_end]
    test_df = df[val_end:]
    
    return train_df, val_df, test_df


def save_datasets():
    """Generate and save conversation intent datasets."""
    
    output_dir = Path(__file__).parent / "conversation_intent"
    output_dir.mkdir(exist_ok=True)
    
    print("Generating conversation intent dataset...")
    train_df, val_df, test_df = create_conversation_intent_dataset()
    
    # Save datasets
    train_path = output_dir / "train.csv"
    val_path = output_dir / "validation.csv"
    test_path = output_dir / "test.csv"
    
    train_df.to_csv(train_path, index=False)
    val_df.to_csv(val_path, index=False)
    test_df.to_csv(test_path, index=False)
    
    print(f"\n✅ Dataset created successfully!")
    print(f"\nStatistics:")
    print(f"  Train samples: {len(train_df)}")
    print(f"  Validation samples: {len(val_df)}")
    print(f"  Test samples: {len(test_df)}")
    print(f"  Total samples: {len(train_df) + len(val_df) + len(test_df)}")
    
    print(f"\nIntent distribution (train):")
    print(train_df['intent'].value_counts().sort_index())
    
    print(f"\nLanguage distribution (train):")
    print(train_df['language'].value_counts())
    
    print(f"\nFiles saved:")
    print(f"  {train_path}")
    print(f"  {val_path}")
    print(f"  {test_path}")


if __name__ == "__main__":
    save_datasets()
