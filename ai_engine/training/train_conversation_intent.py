"""
Train lightweight conversation intent classifier for voice calling agent.

Trains a TF-IDF + Logistic Regression model on 9 conversation intents:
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
import joblib
from pathlib import Path
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    f1_score,
    confusion_matrix
)
import numpy as np

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "datasets" / "conversation_intent"
MODEL_DIR = BASE_DIR / "models"
EVAL_DIR = BASE_DIR / "evaluation" / "reports"

# Create directories
MODEL_DIR.mkdir(parents=True, exist_ok=True)
EVAL_DIR.mkdir(parents=True, exist_ok=True)


def load_data():
    """Load conversation intent datasets."""
    print("Loading datasets...")
    
    train_df = pd.read_csv(DATA_DIR / "train.csv")
    val_df = pd.read_csv(DATA_DIR / "validation.csv")
    test_df = pd.read_csv(DATA_DIR / "test.csv")
    
    # Extract features and labels
    X_train = train_df["text"].astype(str)
    y_train = train_df["intent"].astype(str)
    
    X_val = val_df["text"].astype(str)
    y_val = val_df["intent"].astype(str)
    
    X_test = test_df["text"].astype(str)
    y_test = test_df["intent"].astype(str)
    
    print(f"  Train: {len(X_train)} samples")
    print(f"  Validation: {len(X_val)} samples")
    print(f"  Test: {len(X_test)} samples")
    print(f"  Number of intents: {y_train.nunique()}")
    
    return X_train, y_train, X_val, y_val, X_test, y_test


def create_model():
    """Create TF-IDF + Logistic Regression pipeline."""
    
    model = Pipeline([
        ("tfidf", TfidfVectorizer(
            analyzer="char_wb",  # Character n-grams work better for multilingual
            ngram_range=(2, 5),
            min_df=1,
            max_features=10000,
            lowercase=True,
        )),
        ("classifier", LogisticRegression(
            max_iter=1000,
            class_weight="balanced",  # Handle class imbalance
            random_state=42,
            solver="lbfgs",
        ))
    ])
    
    return model


def evaluate_model(model, X, y, dataset_name="Test"):
    """Evaluate model and return metrics."""
    
    print(f"\n{'='*60}")
    print(f"{dataset_name.upper()} SET EVALUATION")
    print(f"{'='*60}")
    
    # Predictions
    y_pred = model.predict(X)
    y_proba = model.predict_proba(X)
    
    # Metrics
    accuracy = accuracy_score(y, y_pred)
    macro_f1 = f1_score(y, y_pred, average="macro", zero_division=0)
    weighted_f1 = f1_score(y, y_pred, average="weighted", zero_division=0)
    
    print(f"\nOverall Metrics:")
    print(f"  Accuracy:    {accuracy:.4f}")
    print(f"  Macro F1:    {macro_f1:.4f}")
    print(f"  Weighted F1: {weighted_f1:.4f}")
    
    # Per-class metrics
    print(f"\nPer-Intent Classification Report:")
    print(classification_report(y, y_pred, zero_division=0))
    
    # Confusion matrix
    cm = confusion_matrix(y, y_pred, labels=sorted(y.unique()))
    print(f"\nConfusion Matrix:")
    print(f"Labels: {sorted(y.unique())}")
    print(cm)
    
    # Confidence distribution
    confidences = np.max(y_proba, axis=1)
    print(f"\nConfidence Distribution:")
    print(f"  Mean: {confidences.mean():.4f}")
    print(f"  Std:  {confidences.std():.4f}")
    print(f"  Min:  {confidences.min():.4f}")
    print(f"  Max:  {confidences.max():.4f}")
    
    return {
        "accuracy": accuracy,
        "macro_f1": macro_f1,
        "weighted_f1": weighted_f1,
        "classification_report": classification_report(y, y_pred, zero_division=0),
        "confusion_matrix": cm,
        "confidence_stats": {
            "mean": float(confidences.mean()),
            "std": float(confidences.std()),
            "min": float(confidences.min()),
            "max": float(confidences.max()),
        }
    }


def save_evaluation_report(metrics, model_name="conversation_intent"):
    """Save evaluation report to file."""
    
    report_path = EVAL_DIR / f"{model_name}_evaluation.txt"
    
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("="*70 + "\n")
        f.write("CONVERSATION INTENT CLASSIFIER EVALUATION REPORT\n")
        f.write("="*70 + "\n\n")
        
        f.write("Model: TF-IDF + Logistic Regression\n")
        f.write("Task: 9-class conversation intent classification\n")
        f.write("Languages: English, Hindi, Hinglish\n\n")
        
        f.write("INTENTS:\n")
        intents = [
            "greeting", "interested", "not_interested", "callback",
            "pricing_question", "product_question", "human_escalation",
            "wrong_number", "unknown"
        ]
        for i, intent in enumerate(intents, 1):
            f.write(f"  {i}. {intent}\n")
        
        f.write("\n" + "="*70 + "\n")
        f.write("TEST SET METRICS\n")
        f.write("="*70 + "\n\n")
        
        f.write(f"Accuracy:    {metrics['accuracy']:.4f}\n")
        f.write(f"Macro F1:    {metrics['macro_f1']:.4f}\n")
        f.write(f"Weighted F1: {metrics['weighted_f1']:.4f}\n\n")
        
        f.write("CLASSIFICATION REPORT:\n")
        f.write(metrics['classification_report'])
        f.write("\n")
        
        f.write("\nCONFIDENCE STATISTICS:\n")
        for key, value in metrics['confidence_stats'].items():
            f.write(f"  {key.capitalize()}: {value:.4f}\n")
    
    print(f"\n✅ Evaluation report saved: {report_path}")


def test_model_examples(model):
    """Test model with example utterances."""
    
    print(f"\n{'='*60}")
    print("TESTING WITH EXAMPLE UTTERANCES")
    print(f"{'='*60}\n")
    
    test_examples = [
        "hello good morning",
        "yes i am interested",
        "no thanks not needed",
        "call me later please",
        "how much does it cost",
        "what is this product",
        "i want to talk to your manager",
        "wrong number",
        "what did you say",
        "हाँ मुझे चाहिए",
        "नहीं जरूरत नहीं है",
        "बाद में फोन करो",
        "kitna hai price",
        "mujhe interest hai",
    ]
    
    for text in test_examples:
        pred = model.predict([text])[0]
        proba = model.predict_proba([text])[0]
        confidence = max(proba)
        
        print(f"Text: '{text}'")
        print(f"  → Intent: {pred} (confidence: {confidence:.3f})\n")


def main():
    """Main training pipeline."""
    
    print("\n" + "="*70)
    print("TRAINING CONVERSATION INTENT CLASSIFIER")
    print("="*70 + "\n")
    
    # Load data
    X_train, y_train, X_val, y_val, X_test, y_test = load_data()
    
    # Create model
    print("\nCreating model...")
    model = create_model()
    
    # Train
    print("\nTraining model...")
    model.fit(X_train, y_train)
    print("✅ Training complete!")
    
    # Evaluate on validation set
    val_metrics = evaluate_model(model, X_val, y_val, "Validation")
    
    # Evaluate on test set
    test_metrics = evaluate_model(model, X_test, y_test, "Test")
    
    # Save evaluation report
    save_evaluation_report(test_metrics)
    
    # Test with examples
    test_model_examples(model)
    
    # Save model
    model_path = MODEL_DIR / "conversation_intent.joblib"
    joblib.dump(model, model_path)
    print(f"\n✅ Model saved: {model_path}")
    
    print("\n" + "="*70)
    print("TRAINING COMPLETE!")
    print("="*70)
    print(f"\nFinal Test Accuracy: {test_metrics['accuracy']:.4f}")
    print(f"Final Test Macro F1: {test_metrics['macro_f1']:.4f}")


if __name__ == "__main__":
    main()
