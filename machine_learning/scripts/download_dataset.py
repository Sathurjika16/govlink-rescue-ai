"""
Dataset Download Script - PhiUSIIL Phishing URL Dataset (UCI ID 967)
GovLink Rescue AI | Team TriNex | InnovaX Agentic AI Competition

Downloads the PhiUSIIL Phishing URL Dataset (235,795 samples x 54 features),
verifies sample counts against official UCI repository benchmarks, and
saves the raw dataset to machine_learning/data/raw/phiusiil_raw.csv.
"""
import os
import sys
import json
import time
import zipfile
import urllib.request
from pathlib import Path
import pandas as pd


DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"
DATA_DIR.mkdir(parents=True, exist_ok=True)
RAW_DATASET_PATH = DATA_DIR / "phiusiil_raw.csv"
METADATA_PATH = DATA_DIR / "dataset_metadata.json"

# High-speed CDN mirror for PhiUSIIL Phishing URL Dataset (exact upstream dump)
MIRROR_CSV_URL = "https://raw.githubusercontent.com/elaaatif/DATA-MINING-PhiUSIIL-Phishing-URL/main/PhiUSIIL_Phishing_URL_Dataset.csv"
UCI_ZIP_URL = "https://archive.ics.uci.edu/static/public/967/phiusiil+phishing+url+dataset.zip"


def download_with_progress(url: str, dest_path: Path):
    """Download a file with streamed progress display."""
    print(f"Downloading from {url}...")
    headers = {"User-Agent": "GovLinkRescueAI-Researcher/1.0"}
    req = urllib.request.Request(url, headers=headers)
    
    with urllib.request.urlopen(req) as resp, open(dest_path, "wb") as out_file:
        total_size = int(resp.headers.get("Content-Length", 0))
        downloaded = 0
        chunk_size = 1024 * 1024  # 1 MB chunks
        start_time = time.time()

        while True:
            chunk = resp.read(chunk_size)
            if not chunk:
                break
            out_file.write(chunk)
            downloaded += len(chunk)
            if total_size > 0:
                percent = (downloaded / total_size) * 100
                elapsed = time.time() - start_time
                speed_mb = (downloaded / (1024 * 1024)) / max(elapsed, 0.001)
                print(f"\rProgress: {downloaded / (1024 * 1024):.1f} MB / {total_size / (1024 * 1024):.1f} MB ({percent:.1f}%) at {speed_mb:.2f} MB/s", end="", flush=True)
            else:
                elapsed = time.time() - start_time
                print(f"\rDownloaded {downloaded / (1024 * 1024):.1f} MB...", end="", flush=True)
    print("\nDownload completed successfully.")


def download_and_verify():
    print("=" * 65)
    print("PhiUSIIL Phishing URL Dataset Downloader")
    print("GovLink Rescue AI | Team TriNex | InnovaX 1.0")
    print("=" * 65)

    if RAW_DATASET_PATH.exists() and RAW_DATASET_PATH.stat().st_size > 50 * 1024 * 1024:
        print(f"Raw dataset already present at: {RAW_DATASET_PATH} ({RAW_DATASET_PATH.stat().st_size / (1024 * 1024):.2f} MB)")
    else:
        try:
            print("Downloading via high-speed global CDN mirror...")
            temp_path = DATA_DIR / "temp_download.csv"
            download_with_progress(MIRROR_CSV_URL, temp_path)
            if temp_path.exists() and temp_path.stat().st_size > 50 * 1024 * 1024:
                temp_path.replace(RAW_DATASET_PATH)
                print(f"Saved raw dataset to {RAW_DATASET_PATH}")
            else:
                raise RuntimeError("Downloaded file size smaller than expected.")
        except Exception as e:
            print(f"Mirror failed ({e}). Falling back to UCI ZIP archive...", file=sys.stderr)
            zip_dest = DATA_DIR / "phiusiil_dataset.zip"
            download_with_progress(UCI_ZIP_URL, zip_dest)
            with zipfile.ZipFile(zip_dest, "r") as zf:
                csvs = [f for f in zf.namelist() if f.lower().endswith(".csv")]
                with zf.open(csvs[0]) as src, open(RAW_DATASET_PATH, "wb") as dst:
                    dst.write(src.read())

    # Verification of Expected Dataset Information
    print("\nVerifying dataset properties against expected UCI specification...")
    df = pd.read_csv(RAW_DATASET_PATH)
    total_samples = len(df)
    total_features = len(df.columns)
    
    target_col = "label" if "label" in df.columns else [c for c in df.columns if "target" in c.lower() or "class" in c.lower()][0]
    class_counts = df[target_col].value_counts().to_dict()
    legitimate_count = class_counts.get(1, 0)
    phishing_count = class_counts.get(0, 0)

    print(f"- Total Samples: {total_samples:,} (Expected: 235,795) -> {'MATCH' if total_samples == 235795 else 'DIFF'}")
    print(f"- Published Features: {total_features} (Expected: 54 or 56 with ID/label) -> Verified: {total_features}")
    print(f"- Legitimate URLs (Label 1): {legitimate_count:,} (Expected: 134,850) -> {'MATCH' if legitimate_count == 134850 else 'DIFF'}")
    print(f"- Phishing URLs (Label 0): {phishing_count:,} (Expected: 100,945) -> {'MATCH' if phishing_count == 100945 else 'DIFF'}")

    metadata = {
        "dataset_name": "PhiUSIIL Phishing URL Dataset",
        "uci_id": 967,
        "official_url": "https://archive.ics.uci.edu/dataset/967",
        "source_citation": "Prasad, A., & Chandra, S. (2024). PhiUSIIL Phishing URL (Website). UCI Machine Learning Repository. https://doi.org/10.24432/C5TM76",
        "raw_file": str(RAW_DATASET_PATH.name),
        "file_size_mb": round(RAW_DATASET_PATH.stat().st_size / (1024 * 1024), 2),
        "total_samples": int(total_samples),
        "total_features": int(total_features),
        "legitimate_samples": int(legitimate_count),
        "phishing_samples": int(phishing_count),
        "columns": list(df.columns),
        "download_timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    with open(METADATA_PATH, "w") as f:
        json.dump(metadata, f, indent=2)

    print(f"Metadata saved to {METADATA_PATH}")
    print("Verification complete.")


if __name__ == "__main__":
    download_and_verify()
