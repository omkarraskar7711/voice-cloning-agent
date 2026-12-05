
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

RAW_DIR = BASE_DIR / "datasets" / "raw"
PROCESSED_DIR = BASE_DIR / "datasets" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

files = [
    "english_train.csv",
    "english_validation.csv",
    "english_test.csv",
    "hindi_train.csv",
    "hindi_validation.csv",
    "hindi_test.csv"
]

for filename in files:

    print(f"\nProcessing {filename}")

    df = pd.read_csv(RAW_DIR / filename)

    print("Original rows:", len(df))
    print("Columns:", df.columns.tolist())

    # Remove exact duplicate rows
    df = df.drop_duplicates()

    # Remove rows with missing text or intent
    df = df.dropna(subset=["utt", "intent"])

    # Clean text
    df["utt"] = (
        df["utt"]
        .astype(str)
        .str.strip()
    )

    # Remove empty utterances
    df = df[df["utt"] != ""]

    output_file = PROCESSED_DIR / filename

    df.to_csv(
        output_file,
        index=False,
        encoding="utf-8-sig"
    )

    print("Cleaned rows:", len(df))
    print("Saved:", output_file)

print("\nAll datasets processed successfully!")
