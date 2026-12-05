
from pathlib import Path
import pandas as pd
from huggingface_hub import hf_hub_download

BASE_DIR = Path(__file__).resolve().parent / "datasets" / "raw"
BASE_DIR.mkdir(parents=True, exist_ok=True)

REPO_ID = "AmazonScience/massive"
REVISION = "c5a3e1060891642996c20cd710b8e707f3fbff32"

for split in ["train", "validation", "test"]:

    filename = f"hi-IN/{split}/0000.parquet"

    print(f"\nDownloading Hindi {split}...")

    try:
        downloaded_file = hf_hub_download(
            repo_id=REPO_ID,
            filename=filename,
            repo_type="dataset",
            revision=REVISION
        )

        df = pd.read_parquet(downloaded_file)

        output_file = BASE_DIR / f"hindi_{split}.csv"

        df.to_csv(
            output_file,
            index=False,
            encoding="utf-8-sig"
        )

        print(f"SUCCESS: {output_file}")
        print(f"Rows: {len(df)}")

    except Exception as error:
        print(f"FAILED: {filename}")
        print(error)

print("\nHindi download process completed!")
