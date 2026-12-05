from pathlib import Path

import pandas as pd
from datasets import load_dataset

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "datasets" / "raw" / "banking77"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

dataset = load_dataset("PolyAI/banking77")
label_names = dataset["train"].features["label"].names

for split_name in ("train", "test"):
    frame = dataset[split_name].to_pandas()
    frame["label"] = frame["label"].map(lambda value: label_names[int(value)])
    output_path = OUTPUT_DIR / f"{split_name}.csv"
    frame.to_csv(output_path, index=False, encoding="utf-8-sig")
    print(f"Saved {len(frame)} rows to {output_path}")