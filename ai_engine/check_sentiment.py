
import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "datasets" / "sentiment"

for file in DATA_DIR.glob("*.csv"):

    print("\n" + "=" * 50)
    print("FILE:", file.name)

    df = pd.read_csv(file)

    print("Shape:", df.shape)
    print("Columns:", df.columns.tolist())

    print("\nFirst 5 records:")
    print(df.head())

    print("\nData types:")
    print(df.dtypes)

    # Inspect possible sentiment label columns
    for col in df.columns:
        if any(word in col.lower() for word in ["label", "sentiment", "class"]):
            print(f"\nValues in {col}:")
            print(df[col].value_counts(dropna=False))

print("\nDataset inspection completed!")
