"""
Dataset Preprocessing Pipeline - PhiUSIIL Phishing URL Dataset
GovLink Rescue AI | Team TriNex | InnovaX Agentic AI Competition

Cleans raw URLs, removes conflicting labels and duplicates, re-computes
the 18 offline lexical features using URLFeatureExtractor, generates
registered-domain group identifiers for GroupKFold splitting, and saves
the clean processed dataset.
"""
import os
import sys
import json
import time
from pathlib import Path
import pandas as pd
import numpy as np

# Ensure project root is in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from machine_learning.src.feature_extractor import URLFeatureExtractor


RAW_DATA_PATH = PROJECT_ROOT / "machine_learning" / "data" / "raw" / "phiusiil_raw.csv"
PROCESSED_DIR = PROJECT_ROOT / "machine_learning" / "data" / "processed"
PARQUET_PATH = PROCESSED_DIR / "phiusiil_processed.parquet"
CSV_GZ_PATH = PROCESSED_DIR / "phiusiil_processed.csv.gz"
SUMMARY_PATH = PROCESSED_DIR / "preprocessing_summary.json"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


def preprocess_dataset():
    print("=" * 70)
    print("PhiUSIIL Preprocessing & Feature Extraction Pipeline")
    print("GovLink Rescue AI | Team TriNex")
    print("=" * 70)

    if not RAW_DATA_PATH.exists():
        raise FileNotFoundError(f"Raw dataset not found at {RAW_DATA_PATH}")

    start_time = time.time()
    print(f"Loading raw dataset from {RAW_DATA_PATH}...")
    df_raw = pd.read_csv(RAW_DATA_PATH)
    initial_count = len(df_raw)
    print(f"Loaded {initial_count:,} raw records.")

    url_col = "URL" if "URL" in df_raw.columns else [c for c in df_raw.columns if "url" in c.lower()][0]
    target_col = "label" if "label" in df_raw.columns else [c for c in df_raw.columns if "target" in c.lower() or "class" in c.lower()][0]

    # Step 1: Handle Missing or Empty URLs
    print("\n--- Step 1: Handling Missing/Malformed URLs ---")
    valid_mask = df_raw[url_col].notnull() & (df_raw[url_col].astype(str).str.strip() != "")
    missing_count = int((~valid_mask).sum())
    df_valid = df_raw[valid_mask].copy()
    print(f"Removed {missing_count} missing/empty URLs. Remaining: {len(df_valid):,}")

    # Step 2: Handle Conflicting Labels (Same URL having both label 0 and label 1)
    print("\n--- Step 2: Resolving Conflicting Labels ---")
    url_label_counts = df_valid.groupby(url_col)[target_col].nunique()
    conflicting_urls = set(url_label_counts[url_label_counts > 1].index)
    conflicting_count = len(conflicting_urls)
    
    # Remove all records corresponding to ambiguous conflicting URLs
    is_conflicting = df_valid[url_col].isin(conflicting_urls)
    conflicting_rows_removed = int(is_conflicting.sum())
    df_clean = df_valid[~is_conflicting].copy()
    print(f"Identified {conflicting_count:,} URLs with conflicting labels ({conflicting_rows_removed:,} rows).")
    print(f"Safely removed conflicting ambiguous records. Remaining: {len(df_clean):,}")

    # Step 3: Handle Duplicate URLs with Identical Labels (Deduplication)
    print("\n--- Step 3: Deduplicating Identical URLs ---")
    before_dedup = len(df_clean)
    df_dedup = df_clean.drop_duplicates(subset=[url_col], keep="first").copy()
    duplicates_removed = before_dedup - len(df_dedup)
    print(f"Removed {duplicates_removed:,} exact duplicate URL entries. Unique remaining: {len(df_dedup):,}")

    # Step 4: Re-extract 18 Pure Lexical Features using URLFeatureExtractor
    print("\n--- Step 4: Extracting 18 URL-Only Features ---")
    print("Initializing offline URLFeatureExtractor...")
    extractor = URLFeatureExtractor()

    urls = df_dedup[url_col].astype(str).tolist()
    labels = df_dedup[target_col].astype(int).tolist()

    print(f"Extracting features for {len(urls):,} URLs (zero network calls guaranteed)...")
    batch_start = time.time()
    feature_records = []
    domain_groups = []

    for idx, u in enumerate(urls):
        feat = extractor.extract_features(u)
        feature_records.append(feat)
        domain_groups.append(extractor.extract_domain_group(u))
        if (idx + 1) % 50000 == 0 or (idx + 1) == len(urls):
            elapsed = time.time() - batch_start
            print(f"Processed {idx + 1:,} / {len(urls):,} URLs ({((idx + 1) / len(urls)) * 100:.1f}%) in {elapsed:.1f}s")

    # Step 5: Construct Processed DataFrame
    print("\n--- Step 5: Structuring Processed Dataset ---")
    df_features = pd.DataFrame(feature_records)
    
    # Verify all features are strictly numeric and non-null
    assert len(df_features.columns) == 18, f"Expected 18 features, got {len(df_features.columns)}"
    assert df_features.isnull().sum().sum() == 0, "Null values detected in extracted features"

    # Add metadata columns (NOT input features)
    # Target column: 'label' (0=Phishing, 1=Legitimate)
    # Metadata columns: 'raw_url', 'domain_group' (for GroupKFold splitting)
    df_final = df_features.copy()
    df_final["label"] = labels
    df_final["domain_group"] = domain_groups
    df_final["raw_url"] = urls

    # Reorder columns: features first, then label, then metadata
    feature_cols = extractor.FEATURE_NAMES
    meta_cols = ["label", "domain_group", "raw_url"]
    df_final = df_final[feature_cols + meta_cols]

    # Step 6: Class Distribution and Domain Group Analysis
    final_class_counts = df_final["label"].value_counts().to_dict()
    num_unique_domains = df_final["domain_group"].nunique()
    print(f"\nFinal Processed Dataset Summary:")
    print(f"- Total Samples: {len(df_final):,}")
    print(f"- Legitimate (1): {final_class_counts.get(1, 0):,} ({(final_class_counts.get(1, 0) / len(df_final)) * 100:.2f}%)")
    print(f"- Phishing (0): {final_class_counts.get(0, 0):,} ({(final_class_counts.get(0, 0) / len(df_final)) * 100:.2f}%)")
    print(f"- Unique Registered Domains (for GroupKFold): {num_unique_domains:,}")
    print(f"- Extracted Numeric Features: {len(feature_cols)} ({feature_cols})")

    # Step 7: Save to Disk (Parquet & Compressed CSV)
    print("\n--- Step 7: Saving Processed Dataset ---")
    print(f"Saving Parquet to {PARQUET_PATH}...")
    df_final.to_parquet(PARQUET_PATH, index=False, compression="snappy")
    print(f"Parquet saved ({PARQUET_PATH.stat().st_size / (1024 * 1024):.2f} MB)")

    print(f"Saving Compressed CSV to {CSV_GZ_PATH}...")
    df_final.to_csv(CSV_GZ_PATH, index=False, compression="gzip")
    print(f"Compressed CSV saved ({CSV_GZ_PATH.stat().st_size / (1024 * 1024):.2f} MB)")

    # Save Preprocessing Summary
    summary = {
        "pipeline_name": "GovLink Rescue AI - Phase 2A Preprocessing",
        "raw_samples": initial_count,
        "missing_urls_removed": missing_count,
        "conflicting_urls_count": conflicting_count,
        "conflicting_rows_removed": conflicting_rows_removed,
        "duplicates_removed": duplicates_removed,
        "final_samples": len(df_final),
        "final_legitimate_count": final_class_counts.get(1, 0),
        "final_phishing_count": final_class_counts.get(0, 0),
        "unique_domain_groups": num_unique_domains,
        "feature_count": len(feature_cols),
        "feature_names": feature_cols,
        "target_column": "label",
        "group_column": "domain_group",
        "url_column": "raw_url",
        "output_files": {
            "parquet": str(PARQUET_PATH.name),
            "parquet_size_mb": round(PARQUET_PATH.stat().st_size / (1024 * 1024), 2),
            "csv_gz": str(CSV_GZ_PATH.name),
            "csv_gz_size_mb": round(CSV_GZ_PATH.stat().st_size / (1024 * 1024), 2),
        },
        "total_elapsed_seconds": round(time.time() - start_time, 2),
    }

    with open(SUMMARY_PATH, "w") as f:
        json.dump(summary, f, indent=2)

    print(f"\nPreprocessing summary saved to {SUMMARY_PATH}")
    print("Preprocessing pipeline completed successfully.")
    return summary


if __name__ == "__main__":
    preprocess_dataset()
