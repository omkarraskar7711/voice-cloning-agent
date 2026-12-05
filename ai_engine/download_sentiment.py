
from pathlib import Path
from huggingface_hub import hf_hub_download
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent / "datasets" / "sentiment"
BASE_DIR.mkdir(parents=True, exist_ok=True)

languages = {
    "hi": "hindi",
    "mr": "marathi"
}

for code, language in languages.items():

    for split in ["validation", "test"]:

        filename = f"data/{split}/{code}.json"

        print(f"\nDownloading {language} {split}...")

        try:
            path = hf_hub_download(
                repo_id="ai4bharat/IndicSentiment",
                filename=filename,
                repo_type="dataset"
            )

            df = pd.read_json(path, lines=True)

            output = BASE_DIR / f"{language}_{split}.csv"
            df.to_csv(output, index=False, encoding="utf-8-sig")

            print("Saved:", output)
            print("Rows:", len(df))
            print("Columns:", df.columns.tolist())

        except Exception as e:
            print("Download failed:", e)

print("\nSentiment dataset download finished!")
