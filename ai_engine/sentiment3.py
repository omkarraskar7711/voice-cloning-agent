"""Train Hindi and Marathi binary sentiment baselines from IndicSentiment CSV files.

The available files contain Positive and Negative labels only. The provided
validation file is split into an internal train/validation pair; the provided
test file is held back for final evaluation.
"""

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
TEXT_COLUMN = "INDIC REVIEW"
LABEL_COLUMN = "LABEL"
LANGUAGES = ("hindi", "marathi")


def clean_rows(frame: pd.DataFrame, file_path: Path) -> pd.DataFrame:
    required = {TEXT_COLUMN, LABEL_COLUMN}
    missing = required - set(frame.columns)
    if missing:
        raise ValueError(f"{file_path.name} is missing columns: {sorted(missing)}")

    frame = frame.dropna(subset=[TEXT_COLUMN, LABEL_COLUMN]).copy()
    frame[TEXT_COLUMN] = frame[TEXT_COLUMN].astype(str).str.strip()
    frame[LABEL_COLUMN] = frame[LABEL_COLUMN].astype(str).str.strip()
    frame = frame[frame[TEXT_COLUMN] != ""]
    return frame


def make_model() -> Pipeline:
    return Pipeline(
        steps=[
            (
                "tfidf",
                TfidfVectorizer(
                    analyzer="char",
                    ngram_range=(2, 5),
                    min_df=2,
                    max_features=100_000,
                ),
            ),
            (
                "classifier",
                LogisticRegression(max_iter=2000, class_weight="balanced"),
            ),
        ]
    )


def main() -> None:
    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    for language in LANGUAGES:
        validation_path = DATA_DIR / f"{language}_validation.csv"
        test_path = DATA_DIR / f"{language}_test.csv"

        if not validation_path.exists() or not test_path.exists():
            raise FileNotFoundError(
                f"Expected both {validation_path.name} and {test_path.name} "
                f"inside {DATA_DIR}"
            )

        validation = clean_rows(pd.read_csv(validation_path), validation_path)
        test = clean_rows(pd.read_csv(test_path), test_path)

        X_train, X_valid, y_train, y_valid = train_test_split(
            validation[TEXT_COLUMN],
            validation[LABEL_COLUMN],
            test_size=0.2,
            random_state=42,
            stratify=validation[LABEL_COLUMN],
        )

        model = make_model()
        model.fit(X_train, y_train)

        valid_predictions = model.predict(X_valid)
        print(f"\n=== {language.title()} internal validation ===")
        print(f"Rows: {len(X_valid)}")
        print(f"Accuracy: {accuracy_score(y_valid, valid_predictions):.4f}")
        print(
            "Macro F1: "
            f"{f1_score(y_valid, valid_predictions, average='macro'):.4f}"
        )
        print(classification_report(y_valid, valid_predictions, zero_division=0))

        test_predictions = model.predict(test[TEXT_COLUMN])
        print(f"=== {language.title()} test ===")
        print(f"Rows evaluated: {len(test)}")
        print(f"Accuracy: {accuracy_score(test[LABEL_COLUMN], test_predictions):.4f}")
        print(
            "Macro F1: "
            f"{f1_score(test[LABEL_COLUMN], test_predictions, average='macro'):.4f}"
        )
        print(classification_report(test[LABEL_COLUMN], test_predictions, zero_division=0))

        model_path = MODEL_DIR / f"sentiment_{language}.joblib"
        joblib.dump(model, model_path)
        print(f"Saved model: {model_path}")


if __name__ == "__main__":
    main()
