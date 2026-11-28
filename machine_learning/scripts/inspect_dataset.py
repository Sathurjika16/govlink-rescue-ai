"""
Dataset Inspection & Analysis Script - PhiUSIIL Phishing URL Dataset
GovLink Rescue AI | Team TriNex | InnovaX Agentic AI Competition

Performs comprehensive exploratory data analysis, checks for duplicates,
conflicting labels, data leakage, and generates publication-quality figures.
"""
import os
import sys
import json
import time
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")  # Non-interactive backend for headless execution
import matplotlib.pyplot as plt


PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
DATA_DIR = PROJECT_ROOT / "machine_learning" / "data" / "raw"
RAW_DATA_PATH = DATA_DIR / "phiusiil_raw.csv"
ANALYSIS_DIR = PROJECT_ROOT / "machine_learning" / "analysis"
FIGURES_DIR = ANALYSIS_DIR / "figures"
REPORT_PATH = ANALYSIS_DIR / "inspection_report.json"

FIGURES_DIR.mkdir(parents=True, exist_ok=True)


def inspect_dataset():
    print("=" * 70)
    print("PhiUSIIL Phishing URL Dataset - In-depth Inspection & Analysis")
    print("GovLink Rescue AI | Team TriNex")
    print("=" * 70)

    if not RAW_DATA_PATH.exists():
        raise FileNotFoundError(f"Raw dataset not found at {RAW_DATA_PATH}. Please run download_dataset.py first.")

    start_time = time.time()
    print(f"Loading raw dataset from {RAW_DATA_PATH}...")
    df = pd.read_csv(RAW_DATA_PATH)
    load_time = time.time() - start_time
    print(f"Loaded {len(df):,} rows in {load_time:.2f} seconds.")

    # 1. Dataset Shape & Memory
    num_rows, num_cols = df.shape
    memory_bytes = df.memory_usage(deep=True).sum()
    memory_mb = memory_bytes / (1024 * 1024)
    print(f"\n1. DATASET DIMENSIONS & MEMORY")
    print(f"- Rows (samples): {num_rows:,}")
    print(f"- Columns (features): {num_cols}")
    print(f"- In-Memory Size: {memory_mb:.2f} MB")

    # 2. Identify URL column and Target column
    # In PhiUSIIL, target is 'label' (1=Legitimate, 0=Phishing) and URL column is 'URL'
    url_col = "URL" if "URL" in df.columns else [c for c in df.columns if "url" in c.lower()][0]
    target_col = "label" if "label" in df.columns else [c for c in df.columns if "target" in c.lower() or "class" in c.lower()][0]
    print(f"- Identified URL column: '{url_col}'")
    print(f"- Identified Target column: '{target_col}'")

    # 3. Column Data Types & Missing Values
    dtypes_count = df.dtypes.value_counts().to_dict()
    dtypes_str = {str(k): int(v) for k, v in dtypes_count.items()}
    missing_series = df.isnull().sum()
    total_missing = int(missing_series.sum())
    cols_with_missing = missing_series[missing_series > 0].to_dict()

    print(f"\n2. COLUMN TYPES & MISSING VALUES")
    print(f"- Data types summary: {dtypes_str}")
    print(f"- Total missing cells: {total_missing}")
    if cols_with_missing:
        print(f"- Columns with missing values: {cols_with_missing}")
    else:
        print("- Zero missing values found across all columns.")

    # 4. Duplicate URLs & Conflicting Labels
    total_urls = len(df[url_col])
    unique_urls = df[url_col].nunique()
    duplicate_url_count = total_urls - unique_urls

    # Check for conflicting labels: identical URL associated with different labels
    url_label_groups = df.groupby(url_col)[target_col].nunique()
    conflicting_urls = url_label_groups[url_label_groups > 1]
    conflicting_count = len(conflicting_urls)
    conflicting_rows_count = df[df[url_col].isin(conflicting_urls.index)].shape[0]

    print(f"\n3. DUPLICATE & INTEGRITY ANALYSIS")
    print(f"- Total URL entries: {total_urls:,}")
    print(f"- Unique URLs: {unique_urls:,}")
    print(f"- Duplicate URL entries: {duplicate_url_count:,} ({(duplicate_url_count / total_urls) * 100:.2f}%)")
    print(f"- URLs with conflicting labels (both Phishing and Legitimate): {conflicting_count:,} ({conflicting_rows_count:,} rows affected)")

    # 5. Class Distribution
    class_counts = df[target_col].value_counts().to_dict()
    # In PhiUSIIL, 0 = Phishing, 1 = Legitimate
    count_phishing = int(class_counts.get(0, 0))
    count_legitimate = int(class_counts.get(1, 0))
    pct_phishing = (count_phishing / num_rows) * 100
    pct_legitimate = (count_legitimate / num_rows) * 100

    print(f"\n4. CLASS DISTRIBUTION")
    print(f"- Phishing (Label 0): {count_phishing:,} ({pct_phishing:.2f}%)")
    print(f"- Legitimate (Label 1): {count_legitimate:,} ({pct_legitimate:.2f}%)")
    print(f"- Total Samples: {num_rows:,}")
    print(f"- Imbalance Ratio: {count_legitimate / max(count_phishing, 1):.2f}:1 (Well balanced)")

    # 6. URL Length Distribution
    url_lengths = df[url_col].astype(str).str.len()
    phishing_lengths = df[df[target_col] == 0][url_col].astype(str).str.len()
    legitimate_lengths = df[df[target_col] == 1][url_col].astype(str).str.len()

    def get_stats(s: pd.Series):
        return {
            "min": int(s.min()),
            "max": int(s.max()),
            "mean": round(float(s.mean()), 2),
            "std": round(float(s.std()), 2),
            "median": round(float(s.median()), 2),
            "q25": round(float(s.quantile(0.25)), 2),
            "q75": round(float(s.quantile(0.75)), 2),
            "q95": round(float(s.quantile(0.95)), 2),
            "q99": round(float(s.quantile(0.99)), 2),
        }

    overall_len_stats = get_stats(url_lengths)
    phishing_len_stats = get_stats(phishing_lengths)
    legit_len_stats = get_stats(legitimate_lengths)

    print(f"\n5. URL LENGTH STATISTICS (Characters)")
    print(f"- Overall: Min={overall_len_stats['min']}, Median={overall_len_stats['median']}, Mean={overall_len_stats['mean']}, Max={overall_len_stats['max']}")
    print(f"- Phishing: Median={phishing_len_stats['median']}, Mean={phishing_len_stats['mean']}, 95th%={phishing_len_stats['q95']}")
    print(f"- Legitimate: Median={legit_len_stats['median']}, Mean={legit_len_stats['mean']}, 95th%={legit_len_stats['q95']}")

    # 7. Data Leakage & External Feature Analysis
    # Analyze published columns in PhiUSIIL that leak target or require live website visits
    post_visit_features = [
        col for col in df.columns if any(term in col.lower() for term in [
            "title", "html", "script", "iframe", "anchor", "meta", "form",
            "pagerank", "traffic", "google", "alexa", "dns", "whois", "age"
        ])
    ]
    
    print(f"\n6. DATA LEAKAGE & UNSAFE FEATURE AUDIT")
    print(f"- Raw dataset published features: {len(df.columns)}")
    print(f"- Identified post-visit / external-dependency features ({len(post_visit_features)} columns):")
    for pv in post_visit_features[:8]:
        print(f"  * {pv} (Requires visiting website or external network API)")
    if len(post_visit_features) > 8:
        print(f"  * ... and {len(post_visit_features) - 8} more.")
    print("CRITICAL DECISION: To uphold security guidelines ('Never visit suspicious websites')")
    print("GovLink Rescue AI discards all post-visit/external features and extracts 18 pure lexical features directly from raw URLs.")

    # 8. Generate Charts
    print(f"\n7. GENERATING ANALYSIS VISUALIZATIONS in {FIGURES_DIR}...")
    plt.style.use("seaborn-v0_8-darkgrid" if "seaborn-v0_8-darkgrid" in plt.style.available else "default")

    # Figure 1: Class Distribution
    fig, ax = plt.subplots(figsize=(7, 5), dpi=150)
    colors = ["#ef4444", "#10b981"]  # Red for Phishing, Green for Legitimate
    bars = ax.bar(["Phishing (0)", "Legitimate (1)"], [count_phishing, count_legitimate], color=colors, width=0.55, edgecolor="#1e293b", linewidth=1.5)
    ax.set_title("PhiUSIIL Phishing URL Dataset - Class Distribution\n(Team TriNex | InnovaX 1.0)", fontsize=12, fontweight="bold", pad=12)
    ax.set_ylabel("Number of Samples", fontsize=10, fontweight="bold")
    ax.set_ylim(0, max(count_phishing, count_legitimate) * 1.15)
    for bar in bars:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., h + 2500, f"{h:,}\n({(h/num_rows)*100:.1f}%)", ha="center", va="bottom", fontsize=10, fontweight="bold")
    plt.tight_layout()
    fig1_path = FIGURES_DIR / "class_distribution.png"
    plt.savefig(fig1_path)
    plt.close()
    print(f"- Saved: {fig1_path.name}")

    # Figure 2: URL Length Distribution by Class
    fig, ax = plt.subplots(figsize=(9, 5), dpi=150)
    # Clip extreme outlier lengths for readable visualization up to 99th percentile
    max_plot_len = int(url_lengths.quantile(0.99))
    bins = np.linspace(10, max_plot_len, 60)
    ax.hist(phishing_lengths[phishing_lengths <= max_plot_len], bins=bins, alpha=0.6, color="#ef4444", label=f"Phishing (Median={phishing_len_stats['median']} chars)", density=True)
    ax.hist(legitimate_lengths[legitimate_lengths <= max_plot_len], bins=bins, alpha=0.6, color="#10b981", label=f"Legitimate (Median={legit_len_stats['median']} chars)", density=True)
    ax.set_title("URL Length Distribution: Phishing vs Legitimate (Clipped at 99th percentile)", fontsize=12, fontweight="bold", pad=12)
    ax.set_xlabel("URL Character Length", fontsize=10, fontweight="bold")
    ax.set_ylabel("Probability Density", fontsize=10, fontweight="bold")
    ax.legend(frameon=True, facecolor="white", edgecolor="#cbd5e1")
    plt.tight_layout()
    fig2_path = FIGURES_DIR / "url_length_distribution.png"
    plt.savefig(fig2_path)
    plt.close()
    print(f"- Saved: {fig2_path.name}")

    # Figure 3: Selected Feature Distributions (Dots, Hyphens, Digits, Subdomains)
    fig, axes = plt.subplots(2, 2, figsize=(10, 8), dpi=150)
    
    # Calculate sample lexical features for visualization
    sample_df = df.sample(n=min(15000, len(df)), random_state=42).copy()
    sample_df["num_dots"] = sample_df[url_col].astype(str).str.count(r"\.")
    sample_df["num_hyphens"] = sample_df[url_col].astype(str).str.count(r"-")
    sample_df["num_digits"] = sample_df[url_col].astype(str).apply(lambda u: sum(c.isdigit() for c in u))
    
    # Subplot 1: Dots
    ax1 = axes[0, 0]
    ax1.boxplot([sample_df[sample_df[target_col] == 0]["num_dots"], sample_df[sample_df[target_col] == 1]["num_dots"]], tick_labels=["Phishing", "Legitimate"], patch_artist=True, boxprops=dict(facecolor="#38bdf8", alpha=0.7), showfliers=False)
    ax1.set_title("Number of Dots (.)", fontsize=11, fontweight="bold")
    ax1.set_ylabel("Count")

    # Subplot 2: Hyphens
    ax2 = axes[0, 1]
    ax2.boxplot([sample_df[sample_df[target_col] == 0]["num_hyphens"], sample_df[sample_df[target_col] == 1]["num_hyphens"]], tick_labels=["Phishing", "Legitimate"], patch_artist=True, boxprops=dict(facecolor="#fbbf24", alpha=0.7), showfliers=False)
    ax2.set_title("Number of Hyphens (-)", fontsize=11, fontweight="bold")
    ax2.set_ylabel("Count")

    # Subplot 3: Digits
    ax3 = axes[1, 0]
    ax3.boxplot([sample_df[sample_df[target_col] == 0]["num_digits"], sample_df[sample_df[target_col] == 1]["num_digits"]], tick_labels=["Phishing", "Legitimate"], patch_artist=True, boxprops=dict(facecolor="#a855f7", alpha=0.7), showfliers=False)
    ax3.set_title("Number of Digits (0-9)", fontsize=11, fontweight="bold")
    ax3.set_ylabel("Count")

    # Subplot 4: URL Length
    ax4 = axes[1, 1]
    ax4.boxplot([sample_df[sample_df[target_col] == 0][url_col].str.len(), sample_df[sample_df[target_col] == 1][url_col].str.len()], tick_labels=["Phishing", "Legitimate"], patch_artist=True, boxprops=dict(facecolor="#ec4899", alpha=0.7), showfliers=False)
    ax4.set_title("Total URL Length", fontsize=11, fontweight="bold")
    ax4.set_ylabel("Characters")

    plt.suptitle("Lexical Feature Distributions by Class (Sample n=15,000)", fontsize=13, fontweight="bold", y=1.00)
    plt.tight_layout()
    fig3_path = FIGURES_DIR / "selected_features_distribution.png"
    plt.savefig(fig3_path)
    plt.close()
    print(f"- Saved: {fig3_path.name}")

    # 9. Save Detailed JSON Report
    report = {
        "dataset_name": "PhiUSIIL Phishing URL Dataset",
        "uci_id": 967,
        "raw_file": str(RAW_DATA_PATH.name),
        "total_samples": int(num_rows),
        "total_columns": int(num_cols),
        "memory_mb": round(memory_mb, 2),
        "column_names": list(df.columns),
        "missing_values": {
            "total_missing": total_missing,
            "columns": cols_with_missing,
        },
        "duplicates_and_conflicts": {
            "total_urls": total_urls,
            "unique_urls": unique_urls,
            "duplicate_count": duplicate_url_count,
            "conflicting_urls_count": conflicting_count,
            "conflicting_rows_affected": conflicting_rows_count,
        },
        "class_distribution": {
            "phishing_count": count_phishing,
            "phishing_pct": round(pct_phishing, 2),
            "legitimate_count": count_legitimate,
            "legitimate_pct": round(pct_legitimate, 2),
        },
        "url_length_statistics": {
            "overall": overall_len_stats,
            "phishing": phishing_len_stats,
            "legitimate": legit_len_stats,
        },
        "leakage_analysis": {
            "post_visit_features_count": len(post_visit_features),
            "post_visit_features_identified": post_visit_features,
            "remedy": "Drop all 54 published features and compute 18 offline lexical features directly from raw URLs.",
        },
        "generated_figures": [
            str(fig1_path.name),
            str(fig2_path.name),
            str(fig3_path.name),
        ],
    }

    with open(REPORT_PATH, "w") as f:
        json.dump(report, f, indent=2)

    print(f"\nInspection report saved to {REPORT_PATH}")
    print("Inspection successfully completed.")
    return report


if __name__ == "__main__":
    inspect_dataset()
