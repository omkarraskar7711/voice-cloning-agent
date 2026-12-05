from pathlib import Path

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, f1_score
from sklearn.pipeline import Pipeline

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "datasets" / "raw" / "banking77"
MODEL_DIR = BASE_DIR / "models"

train_path = DATA_DIR / "train.csv"
test_path = DATA_DIR / "test.csv"

if not train_path.exists() or not test_path.exists():
    raise FileNotFoundError(
        f"Train/test CSV files not found in {DATA_DIR}. "
        "Run ai_engine\\download_banking77.py first."
    )

train = pd.read_csv(train_path).dropna(subset=["text", "label"])
test = pd.read_csv(test_path).dropna(subset=["text", "label"])

# Convert to native Python types to avoid sklearn dependency issues
train["text"] = train["text"].astype(str)
train["label"] = train["label"].astype(str)
test["text"] = test["text"].astype(str)
test["label"] = test["label"].astype(str)

model = Pipeline([
    ("tfidf", TfidfVectorizer(
        ngram_range=(1, 2),
        min_df=2,
        max_features=200_000,
    )),
    ("classifier", LogisticRegression(max_iter=2000)),
])

print(f"Training on {len(train)} rows...")
X_train = train["text"].values
y_train = train["label"].values
model.fit(X_train, y_train)

X_test = test["text"].values
y_test = test["label"].values
predictions = model.predict(X_test)

print(f"\nTest rows: {len(test)}")
print(f"Accuracy: {accuracy_score(y_test, predictions):.4f}")
print(f"Macro F1: {f1_score(y_test, predictions, average='macro'):.4f}")
print("\nPer-intent results:")
print(classification_report(y_test, predictions, zero_division=0))

MODEL_DIR.mkdir(parents=True, exist_ok=True)
model_path = MODEL_DIR / "banking77_intent.joblib"
joblib.dump(model, model_path)
print(f"\nSaved model: {model_path}")