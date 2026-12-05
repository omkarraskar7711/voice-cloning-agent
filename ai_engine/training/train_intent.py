
import pandas as pd
import joblib

from pathlib import Path
from sklearn.pipeline import Pipeline, FeatureUnion
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    f1_score
)

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = BASE_DIR / "datasets" / "processed"
MODEL_DIR = BASE_DIR / "models"

MODEL_DIR.mkdir(parents=True, exist_ok=True)


def train_language_model(language):

    print(f"\n{'='*50}")
    print(f"TRAINING {language.upper()} INTENT MODEL")
    print(f"{'='*50}")

    # Load datasets
    train_df = pd.read_csv(
        DATA_DIR / f"{language}_train.csv"
    )

    val_df = pd.read_csv(
        DATA_DIR / f"{language}_validation.csv"
    )

    # Extract text and labels
    X_train = train_df["utt"].astype(str)
    y_train = train_df["intent"].astype(str)

    X_val = val_df["utt"].astype(str)
    y_val = val_df["intent"].astype(str)

    print("Training records:", len(X_train))
    print("Validation records:", len(X_val))
    print("Number of intents:", y_train.nunique())

    # TF-IDF + Logistic Regression
    model = Pipeline([
        (
            "features",
            FeatureUnion([
                (
                    "word_tfidf",
                    TfidfVectorizer(
                        analyzer="word",
                        ngram_range=(1, 2),
                        max_features=50000
                    )
                ),
                (
                    "char_tfidf",
                    TfidfVectorizer(
                        analyzer="char",
                        ngram_range=(2, 5),
                        max_features=50000
                    )
                )
            ])
        ),
        (
            "classifier",
            LogisticRegression(
                max_iter=2000,
                class_weight="balanced"
            )
        )
    ])

    # Train
    print("\nTraining model...")
    model.fit(X_train, y_train)

    # Validate
    predictions = model.predict(X_val)

    accuracy = accuracy_score(y_val, predictions)
    macro_f1 = f1_score(
        y_val,
        predictions,
        average="macro",
        zero_division=0
    )

    print("\nVALIDATION RESULTS")
    print("Accuracy:", round(accuracy, 4))
    print("Macro F1:", round(macro_f1, 4))

    print("\nClassification Report:")
    print(
        classification_report(
            y_val,
            predictions,
            zero_division=0
        )
    )

    # Save trained model
    model_path = MODEL_DIR / f"intent_{language}.joblib"

    joblib.dump(model, model_path)

    print("\nModel saved:", model_path)


if __name__ == "__main__":

    train_language_model("english")
    train_language_model("hindi")

    print("\nBoth intent models trained successfully!")
