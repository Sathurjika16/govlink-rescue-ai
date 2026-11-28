"""
Dataset Splitting Pipeline - Group-Based Partitioning
GovLink Rescue AI | Team TriNex | InnovaX Agentic AI Competition

Partitions the processed PhiUSIIL dataset into:
- 70% Training Set
- 15% Validation Set
- 15% Testing Set
Using registered-domain group splitting to guarantee zero domain leakage.
"""
import os
import sys
import json
import time
from pathlib import Path
import pandas as pd
import numpy as np
from sklearn.model_selection import GroupShuffleSplit

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
PROCESSED_DATA_PATH = PROJECT_ROOT / "machine_learning" / "data" / "processed" / "phiusiil_processed.parquet"
SPLIT_META_PATH = PROJECT_ROOT / "machine_learning" / "data" / "processed" / "split_metadata.json"
SPLIT_INDICES_PATH = PROJECT_ROOT / "machine_learning" / "data" / "processed" / "split_indices.parquet"


def split_dataset():
    print("=" * 70)
    print("GovLink Rescue AI - Group-Based Dataset Splitting (Phase 2B)")
    print("=" * 70)

    if not PROCESSED_DATA_PATH.exists():
        raise FileNotFoundError(f"Processed dataset not found at {PROCESSED_DATA_PATH}")

    print(f"Loading processed dataset from {PROCESSED_DATA_PATH}...")
    start_time = time.time()
    df = pd.read_parquet(PROCESSED_DATA_PATH)
    total_samples = len(df)
    print(f"Loaded {total_samples:,} samples with {len(df.columns)} columns in {time.time() - start_time:.2f}s.")

    # Target mapping check:
    # Raw dataset: label 1 = Legitimate, label 0 = Phishing
    # In cybersecurity: Phishing is the positive class of interest
    y_phishing = (df["label"] == 0).astype(int)
    groups = df["domain_group"].values
    unique_domains = df["domain_group"].nunique()
    print(f"Total unique registered domains: {unique_domains:,}")

    # Stage 1: Split into 85% (Train + Val) and 15% (Test)
    print("\nStage 1: Splitting 85% Train+Val and 15% Test using GroupShuffleSplit...")
    gss_test = GroupShuffleSplit(n_splits=1, test_size=0.15, random_state=42)
    train_val_idx, test_idx = next(gss_test.split(df, y_phishing, groups=groups))

    # Stage 2: Split 85% into Train (70% of total) and Val (15% of total)
    # 0.15 / 0.85 = 0.176470588 of train_val
    print("Stage 2: Splitting Train (~70%) and Val (~15%) using GroupShuffleSplit...")
    val_ratio_of_train_val = 0.15 / 0.85
    gss_val = GroupShuffleSplit(n_splits=1, test_size=val_ratio_of_train_val, random_state=42)
    
    train_val_df = df.iloc[train_val_idx]
    train_val_groups = train_val_df["domain_group"].values
    train_sub_idx, val_sub_idx = next(gss_val.split(train_val_df, y_phishing.iloc[train_val_idx], groups=train_val_groups))

    train_idx = train_val_idx[train_sub_idx]
    val_idx = train_val_idx[val_sub_idx]

    # Verification: Assert zero domain overlap
    train_domains = set(df.iloc[train_idx]["domain_group"])
    val_domains = set(df.iloc[val_idx]["domain_group"])
    test_domains = set(df.iloc[test_idx]["domain_group"])

    overlap_train_val = len(train_domains.intersection(val_domains))
    overlap_train_test = len(train_domains.intersection(test_domains))
    overlap_val_test = len(val_domains.intersection(test_domains))

    print(f"\n--- Domain Overlap Verification ---")
    print(f"- Overlap Train & Val: {overlap_train_val} domains -> {'PASS (Zero overlap)' if overlap_train_val == 0 else 'FAIL'}")
    print(f"- Overlap Train & Test: {overlap_train_test} domains -> {'PASS (Zero overlap)' if overlap_train_test == 0 else 'FAIL'}")
    print(f"- Overlap Val & Test: {overlap_val_test} domains -> {'PASS (Zero overlap)' if overlap_val_test == 0 else 'FAIL'}")
    assert overlap_train_val == 0 and overlap_train_test == 0 and overlap_val_test == 0, "Domain leakage detected!"

    # Verification: Total count check
    assert len(train_idx) + len(val_idx) + len(test_idx) == total_samples, "Index mismatch!"

    def get_split_stats(name: str, indices: np.ndarray, domains: set):
        subset_y = y_phishing.iloc[indices]
        n_samples = len(indices)
        n_phish = int(subset_y.sum())
        n_legit = n_samples - n_phish
        pct_phish = (n_phish / n_samples) * 100
        pct_total = (n_samples / total_samples) * 100
        return {
            "name": name,
            "sample_count": n_samples,
            "percentage_of_total": round(pct_total, 2),
            "domain_count": len(domains),
            "phishing_count": n_phish,
            "legitimate_count": n_legit,
            "phishing_percentage": round(pct_phish, 2),
            "imbalance_ratio": round(n_legit / max(n_phish, 1), 2),
        }

    train_stats = get_split_stats("Training Set", train_idx, train_domains)
    val_stats = get_split_stats("Validation Set", val_idx, val_domains)
    test_stats = get_split_stats("Test Set", test_idx, test_domains)

    print("\n--- Actual Split Distributions ---")
    for s in [train_stats, val_stats, test_stats]:
        print(f"{s['name']}:")
        print(f"  * Samples: {s['sample_count']:,} ({s['percentage_of_total']}%)")
        print(f"  * Unique Domains: {s['domain_count']:,}")
        print(f"  * Phishing (Pos): {s['phishing_count']:,} ({s['phishing_percentage']}%) | Legitimate (Neg): {s['legitimate_count']:,}")
        print(f"  * Imbalance Ratio: {s['imbalance_ratio']}:1")

    # Save Split Indices as Parquet for fast loading
    split_arr = np.empty(total_samples, dtype=object)
    split_arr[train_idx] = "train"
    split_arr[val_idx] = "val"
    split_arr[test_idx] = "test"
    split_df = pd.DataFrame({"split": split_arr})
    split_df.to_parquet(SPLIT_INDICES_PATH, index=False)
    print(f"\nSplit assignments saved to {SPLIT_INDICES_PATH}")

    # Save Split Metadata JSON
    metadata = {
        "random_state": 42,
        "splitting_strategy": "GroupShuffleSplit on domain_group",
        "total_samples": total_samples,
        "total_unique_domains": unique_domains,
        "splits": {
            "train": train_stats,
            "val": val_stats,
            "test": test_stats,
        },
        "leakage_verification": {
            "train_val_domain_overlap": overlap_train_val,
            "train_test_domain_overlap": overlap_train_test,
            "val_test_domain_overlap": overlap_val_test,
            "leakage_free": True,
        },
        "positive_class_definition": "Phishing (label 0 in raw PhiUSIIL mapped to 1 in ML evaluation)",
        "negative_class_definition": "Legitimate (label 1 in raw PhiUSIIL mapped to 0 in ML evaluation)",
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    with open(SPLIT_META_PATH, "w") as f:
        json.dump(metadata, f, indent=2)

    print(f"Split metadata saved to {SPLIT_META_PATH}")
    print("Dataset splitting successfully completed.")
    return metadata


if __name__ == "__main__":
    split_dataset()
