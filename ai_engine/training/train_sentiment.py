from pathlib import Path

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "datasets" / "sentiment"
MODEL_DIR = BASE_DIR / "models"
MODEL_DIR.mkdir(parents=True, exist_ok=True)

for language in ("hindi", "marathi"):
    validation_path = DATA_DIR / f"{language}_validation.csv"
    test_path = DATA_DIR / f"{language}_test.csv"

    validation = pd.read_csv(validation_path)
    test = pd.read_csv(test_path)

    # Use the downloaded validation set to create a small train/internal-validation split.
    validation = validation.dropna(subset=["INDIC REVIEW", "LABEL"]).copy()
    validation["INDIC REVIEW"] = validation["INDIC REVIEW"].astype(str).str.strip()
    validation["LABEL"] = validation["LABEL"].astype(str).str.strip()
    validation = validation[validation["INDIC REVIEW"] != ""]

    X_train, X_valid, y_train, y_valid = train_test_split(
        validation["INDIC REVIEW"],
        validation["LABEL"],
        test_size=0.2,
        random_state=42,
        stratify=validation["LABEL"],
    )

    model = Pipeline([
        ("tfidf", TfidfVectorizer(
            analyzer="char",
            ngram_range=(2, 5),
            min_df=2,
            max_features=100_000,
        )),
        ("classifier", LogisticRegression(
            max_iter=2000,
            class_weight="balanced",
        )),
    ])

    model.fit(X_train, y_train)

    print(f"\n=== {language.title()} internal validation ===")
    valid_predictions = model.predict(X_valid)
    print("Accuracy:", round(accuracy_score(y_valid, valid_predictions), 4))
    print("Macro F1:", round(f1_score(y_valid, valid_predictions, average="macro"), 4))
    print(classification_report(y_valid, valid_predictions, zero_division=0))

    # Evaluate only on the provided test file; drop its unlabeled rows.
    test = test.dropna(subset=["INDIC REVIEW", "LABEL"]).copy()
    test["INDIC REVIEW"] = test["INDIC REVIEW"].astype(str).str.strip()
    test["LABEL"] = test["LABEL"].astype(str).str.strip()
    test = test[test["INDIC REVIEW"] != ""]

    test_predictions = model.predict(test["INDIC REVIEW"])

    print(f"=== {language.title()} test ===")
    print("Rows evaluated:", len(test))
    print("Accuracy:", round(accuracy_score(test["LABEL"], test_predictions), 4))
    print("Macro F1:", round(f1_score(test["LABEL"], test_predictions, average="macro"), 4))
    print(classification_report(test["LABEL"], test_predictions, zero_division=0))

    model_path = MODEL_DIR / f"sentiment_{language}.joblib"
    joblib.dump(model, model_path)
    print("Saved:", model_path)