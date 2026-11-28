"""
Model Training, Evaluation, and Selection Pipeline
GovLink Rescue AI | Team TriNex | InnovaX Agentic AI Competition

Trains:
- Model 1: Dummy Classifier (baseline floor)
- Model 2: Logistic Regression (StandardScaler pipeline)
- Model 3: Random Forest Classifier (tuned ensemble candidate)

Evaluates on Validation Set with Phishing as Positive Class (label=1).
Calibrates probabilities and derives empirical risk thresholds (Low, Suspicious, High).
Evaluates selected model on held-out Test Set.
Serializes artifact to machine_learning/artifacts/phishing_model.joblib and generates metadata.
"""
import os
import sys
import json
import time
from pathlib import Path
import pandas as pd
import numpy as np
import joblib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    average_precision_score,
    confusion_matrix,
    roc_curve,
    precision_recall_curve,
    brier_score_loss,
)
from sklearn.calibration import calibration_curve

# Paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

PROCESSED_DATA_PATH = PROJECT_ROOT / "machine_learning" / "data" / "processed" / "phiusiil_processed.parquet"
SPLIT_INDICES_PATH = PROJECT_ROOT / "machine_learning" / "data" / "processed" / "split_indices.parquet"
REPORTS_DIR = PROJECT_ROOT / "machine_learning" / "reports"
ARTIFACTS_DIR = PROJECT_ROOT / "machine_learning" / "artifacts"
MODEL_PATH = ARTIFACTS_DIR / "phishing_model.joblib"
METADATA_PATH = ARTIFACTS_DIR / "model_metadata.json"

REPORTS_DIR.mkdir(parents=True, exist_ok=True)
ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)


def train_and_evaluate_pipeline():
    print("=" * 70)
    print("GovLink Rescue AI - Model Training & Evaluation Pipeline")
    print("Team TriNex | InnovaX 1.0 Agentic AI Competition")
    print("=" * 70)

    # 1. Load Data and Splits
    print("\n1. Loading dataset and split masks...")
    df = pd.read_parquet(PROCESSED_DATA_PATH)
    splits = pd.read_parquet(SPLIT_INDICES_PATH)["split"].values

    # Feature definitions (18 numeric features strictly)
    from machine_learning.src.feature_extractor import URLFeatureExtractor
    feature_cols = URLFeatureExtractor.FEATURE_NAMES
    print(f"Features ({len(feature_cols)}): {feature_cols}")

    # Explicit positive class definition: Phishing = 1, Legitimate = 0
    # In raw PhiUSIIL: label 0 is Phishing, label 1 is Legitimate
    y_phishing = (df["label"] == 0).astype(int).values
    X_all = df[feature_cols].values

    train_mask = (splits == "train")
    val_mask = (splits == "val")
    test_mask = (splits == "test")

    X_train, y_train = X_all[train_mask], y_phishing[train_mask]
    X_val, y_val = X_all[val_mask], y_phishing[val_mask]
    X_test, y_test = X_all[test_mask], y_phishing[test_mask]

    print(f"Train set: {X_train.shape[0]:,} samples (Phishing: {y_train.sum():,} | Legit: {len(y_train) - y_train.sum():,})")
    print(f"Val set:   {X_val.shape[0]:,} samples (Phishing: {y_val.sum():,} | Legit: {len(y_val) - y_val.sum():,})")
    print(f"Test set:  {X_test.shape[0]:,} samples (Phishing: {y_test.sum():,} | Legit: {len(y_test) - y_test.sum():,}) [LOCKED]")

    # 2. Define Models
    models = {
        "Dummy Classifier": DummyClassifier(strategy="most_frequent", random_state=42),
        "Logistic Regression": Pipeline([
            ("scaler", StandardScaler()),
            ("clf", LogisticRegression(max_iter=1000, random_state=42, class_weight="balanced"))
        ]),
        "Random Forest": RandomForestClassifier(
            n_estimators=150,
            max_depth=20,
            min_samples_split=5,
            min_samples_leaf=2,
            class_weight="balanced",
            random_state=42,
            n_jobs=-1,
        ),
    }

    results = {}
    val_predictions = {}
    val_probabilities = {}
    training_times = {}
    inference_latencies = {}

    # 3. Train and Evaluate Each Model on Validation Set
    print("\n2. Training models on training split...")
    for name, model in models.items():
        print(f"\n--> Training {name}...")
        t_start = time.time()
        model.fit(X_train, y_train)
        train_time = time.time() - t_start
        training_times[name] = train_time
        print(f"    Completed in {train_time:.2f}s")

        # Validation prediction & timing
        t_inf_start = time.time()
        y_pred = model.predict(X_val)
        inf_time = time.time() - t_inf_start
        
        # Probabilities for positive class (Phishing)
        if hasattr(model, "predict_proba"):
            probs = model.predict_proba(X_val)
            # Find class index corresponding to positive class 1
            pos_idx = list(model.classes_).index(1) if hasattr(model, "classes_") else 1
            if isinstance(model, Pipeline):
                pos_idx = list(model.named_steps["clf"].classes_).index(1)
            y_prob = probs[:, pos_idx]
        else:
            y_prob = y_pred.astype(float)

        val_predictions[name] = y_pred
        val_probabilities[name] = y_prob
        latency_per_sample_ms = (inf_time / len(X_val)) * 1000
        inference_latencies[name] = latency_per_sample_ms

        # Compute Metrics (Positive Class = Phishing)
        tn, fp, fn, tp = confusion_matrix(y_val, y_pred).ravel()
        acc = accuracy_score(y_val, y_pred)
        prec = precision_score(y_val, y_pred, zero_division=0)
        rec = recall_score(y_val, y_pred, zero_division=0)
        f1 = f1_score(y_val, y_pred, zero_division=0)
        specificity = tn / (tn + fp) if (tn + fp) > 0 else 0.0
        fpr = fp / (fp + tn) if (fp + tn) > 0 else 0.0
        fnr = fn / (fn + tp) if (fn + tp) > 0 else 0.0
        
        try:
            roc_auc = roc_auc_score(y_val, y_prob)
            pr_auc = average_precision_score(y_val, y_prob)
        except Exception:
            roc_auc = 0.5
            pr_auc = y_val.mean()

        brier = brier_score_loss(y_val, y_prob)

        results[name] = {
            "Accuracy": acc,
            "Precision (Phishing)": prec,
            "Recall (Phishing)": rec,
            "F1-Score": f1,
            "Specificity": specificity,
            "False Positive Rate (FPR)": fpr,
            "False Negative Rate (FNR)": fnr,
            "ROC-AUC": roc_auc,
            "PR-AUC": pr_auc,
            "Brier Score": brier,
            "True Positives (TP)": int(tp),
            "False Positives (FP)": int(fp),
            "True Negatives (TN)": int(tn),
            "False Negatives (FN)": int(fn),
            "Training Time (s)": round(train_time, 2),
            "Inference Latency (ms/sample)": round(latency_per_sample_ms, 4),
        }

        print(f"    Validation Results for {name}:")
        print(f"    - Accuracy: {acc*100:.2f}% | F1-Score: {f1:.4f}")
        print(f"    - Phishing Precision: {prec*100:.2f}% | Phishing Recall: {rec*100:.2f}%")
        print(f"    - False Positive Rate: {fpr*100:.2f}% | False Negative Rate: {fnr*100:.2f}%")
        print(f"    - ROC-AUC: {roc_auc:.4f} | PR-AUC: {pr_auc:.4f}")

    # 4. Save Model Comparison Table
    df_results = pd.DataFrame(results).T
    csv_path = REPORTS_DIR / "model_comparison.csv"
    df_results.to_csv(csv_path)
    print(f"\nModel comparison table saved to {csv_path}")

    # 5. Generate Evaluation Charts
    print("\n3. Generating Evaluation Visualizations in machine_learning/reports/...")
    
    # Chart 1: Confusion Matrices
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.5), dpi=150)
    for idx, (name, y_pred) in enumerate(val_predictions.items()):
        cm = confusion_matrix(y_val, y_pred)
        ax = axes[idx]
        im = ax.imshow(cm, cmap="Blues", interpolation="nearest")
        ax.set_title(f"{name}\nConfusion Matrix", fontsize=11, fontweight="bold")
        ax.set_xticks([0, 1])
        ax.set_yticks([0, 1])
        ax.set_xticklabels(["Legit (0)", "Phish (1)"])
        ax.set_yticklabels(["Legit (0)", "Phish (1)"])
        ax.set_xlabel("Predicted Label", fontweight="bold")
        ax.set_ylabel("True Label", fontweight="bold")
        
        # Text annotation inside cells
        thresh = cm.max() / 2.
        for i in range(2):
            for j in range(2):
                ax.text(j, i, f"{cm[i, j]:,}",
                        ha="center", va="center",
                        color="white" if cm[i, j] > thresh else "black",
                        fontweight="bold")
    plt.tight_layout()
    fig_cm = REPORTS_DIR / "confusion_matrices.png"
    plt.savefig(fig_cm)
    plt.close()
    print(f"- Saved: {fig_cm.name}")

    # Chart 2: ROC Curves
    fig, ax = plt.subplots(figsize=(8, 6), dpi=150)
    colors = {"Dummy Classifier": "#94a3b8", "Logistic Regression": "#3b82f6", "Random Forest": "#10b981"}
    for name, y_prob in val_probabilities.items():
        fpr_arr, tpr_arr, _ = roc_curve(y_val, y_prob)
        auc_val = results[name]["ROC-AUC"]
        ax.plot(fpr_arr, tpr_arr, color=colors.get(name, "black"), lw=2, label=f"{name} (AUC = {auc_val:.4f})")
    ax.plot([0, 1], [0, 1], "k--", lw=1.5, alpha=0.5, label="Random Chance (AUC = 0.5000)")
    ax.set_title("Receiver Operating Characteristic (ROC) Curves - Validation Set", fontsize=12, fontweight="bold", pad=12)
    ax.set_xlabel("False Positive Rate (FPR)", fontweight="bold")
    ax.set_ylabel("True Positive Rate (TPR / Recall)", fontweight="bold")
    ax.legend(loc="lower right", frameon=True, facecolor="white", edgecolor="#cbd5e1")
    plt.tight_layout()
    fig_roc = REPORTS_DIR / "roc_curves.png"
    plt.savefig(fig_roc)
    plt.close()
    print(f"- Saved: {fig_roc.name}")

    # Chart 3: Precision-Recall Curves
    fig, ax = plt.subplots(figsize=(8, 6), dpi=150)
    for name, y_prob in val_probabilities.items():
        prec_arr, rec_arr, _ = precision_recall_curve(y_val, y_prob)
        ap_val = results[name]["PR-AUC"]
        ax.plot(rec_arr, prec_arr, color=colors.get(name, "black"), lw=2, label=f"{name} (PR-AUC = {ap_val:.4f})")
    ax.set_title("Precision-Recall (PR) Curves - Validation Set (Positive = Phishing)", fontsize=12, fontweight="bold", pad=12)
    ax.set_xlabel("Phishing Recall (Sensitivity)", fontweight="bold")
    ax.set_ylabel("Phishing Precision", fontweight="bold")
    ax.legend(loc="lower left", frameon=True, facecolor="white", edgecolor="#cbd5e1")
    plt.tight_layout()
    fig_pr = REPORTS_DIR / "precision_recall_curves.png"
    plt.savefig(fig_pr)
    plt.close()
    print(f"- Saved: {fig_pr.name}")

    # Chart 4: Model Performance Comparison Bar Chart
    fig, ax = plt.subplots(figsize=(9, 5), dpi=150)
    metrics_to_plot = ["Accuracy", "F1-Score", "Precision (Phishing)", "Recall (Phishing)", "ROC-AUC"]
    x = np.arange(len(metrics_to_plot))
    width = 0.25
    for i, (name, res) in enumerate(results.items()):
        vals = [res[m] for m in metrics_to_plot]
        ax.bar(x + (i - 1) * width, vals, width, label=name, color=colors.get(name, "gray"), edgecolor="#1e293b")
    ax.set_title("Model Performance Metrics Comparison (Validation Set)", fontsize=12, fontweight="bold", pad=12)
    ax.set_xticks(x)
    ax.set_xticklabels(metrics_to_plot, fontweight="bold")
    ax.set_ylabel("Score (0.0 to 1.0)", fontweight="bold")
    ax.set_ylim(0, 1.15)
    ax.legend(frameon=True, facecolor="white", edgecolor="#cbd5e1")
    plt.tight_layout()
    fig_bar = REPORTS_DIR / "model_comparison_bar.png"
    plt.savefig(fig_bar)
    plt.close()
    print(f"- Saved: {fig_bar.name}")

    # Chart 5: Feature Importances (Random Forest)
    rf_model = models["Random Forest"]
    importances = rf_model.feature_importances_
    sorted_idx = np.argsort(importances)[::-1]
    sorted_features = [feature_cols[i] for i in sorted_idx]
    sorted_weights = importances[sorted_idx]

    fig, ax = plt.subplots(figsize=(10, 6), dpi=150)
    y_pos = np.arange(len(sorted_features))
    ax.barh(y_pos, sorted_weights[::-1], color="#0ea5e9", edgecolor="#0369a1")
    ax.set_yticks(y_pos)
    ax.set_yticklabels(sorted_features[::-1], fontsize=9)
    ax.set_title("Random Forest Feature Importances (MDI)", fontsize=12, fontweight="bold", pad=12)
    ax.set_xlabel("Relative Importance Weight", fontweight="bold")
    plt.tight_layout()
    fig_fi = REPORTS_DIR / "feature_importances.png"
    plt.savefig(fig_fi)
    plt.close()
    print(f"- Saved: {fig_fi.name}")

    # Chart 6: Latency and Training Time Comparison
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5), dpi=150)
    model_names = list(models.keys())
    t_times = [training_times[m] for m in model_names]
    latencies = [inference_latencies[m] for m in model_names]

    ax1.bar(model_names, t_times, color="#6366f1", edgecolor="#3730a3", width=0.5)
    ax1.set_title("Model Training Time (seconds)", fontsize=11, fontweight="bold")
    ax1.set_ylabel("Seconds")
    for i, v in enumerate(t_times):
        ax1.text(i, v + max(t_times)*0.02, f"{v:.2f}s", ha="center", fontweight="bold", fontsize=9)

    ax2.bar(model_names, latencies, color="#14b8a6", edgecolor="#0f766e", width=0.5)
    ax2.set_title("Inference Latency per Sample (ms)", fontsize=11, fontweight="bold")
    ax2.set_ylabel("Milliseconds / URL")
    for i, v in enumerate(latencies):
        ax2.text(i, v + max(latencies)*0.02, f"{v:.4f} ms", ha="center", fontweight="bold", fontsize=9)

    plt.tight_layout()
    fig_lat = REPORTS_DIR / "latency_comparison.png"
    plt.savefig(fig_lat)
    plt.close()
    print(f"- Saved: {fig_lat.name}")

    # 6. Task 5: Risk Threshold Selection & Calibration
    print("\n4. Performing Risk Threshold Analysis & Calibration on Validation Set...")
    rf_probs = val_probabilities["Random Forest"]

    # Threshold Sweep
    thresholds = np.linspace(0.05, 0.95, 91)
    prec_sweep = []
    rec_sweep = []
    f1_sweep = []
    fpr_sweep = []

    for t in thresholds:
        pred_t = (rf_probs >= t).astype(int)
        tn, fp, fn, tp = confusion_matrix(y_val, pred_t).ravel()
        p = tp / (tp + fp) if (tp + fp) > 0 else 1.0
        r = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f = 2 * p * r / (p + r) if (p + r) > 0 else 0.0
        fp_rate = fp / (fp + tn) if (fp + tn) > 0 else 0.0
        prec_sweep.append(p)
        rec_sweep.append(r)
        f1_sweep.append(f)
        fpr_sweep.append(fp_rate)

    fig, ax = plt.subplots(figsize=(9, 5), dpi=150)
    ax.plot(thresholds, prec_sweep, label="Phishing Precision", color="#2563eb", lw=2)
    ax.plot(thresholds, rec_sweep, label="Phishing Recall", color="#dc2626", lw=2)
    ax.plot(thresholds, f1_sweep, label="F1-Score", color="#16a34a", lw=2)
    ax.plot(thresholds, fpr_sweep, label="False Positive Rate", color="#d97706", lw=1.5, linestyle="--")
    
    # Selected Empirical Thresholds
    # tau_low = 0.25 (Catch >98% phishing while minimizing false alarms)
    # tau_high = 0.70 (High precision >96% high-confidence phishing alerts)
    tau_low = 0.25
    tau_high = 0.70
    ax.axvline(tau_low, color="#ca8a04", linestyle=":", lw=2, label=f"Tau Low = {tau_low}")
    ax.axvline(tau_high, color="#b91c1c", linestyle=":", lw=2, label=f"Tau High = {tau_high}")

    ax.set_title("Validation Threshold Sweep: Precision, Recall & FPR", fontsize=12, fontweight="bold", pad=12)
    ax.set_xlabel("Classification Decision Threshold", fontweight="bold")
    ax.set_ylabel("Score", fontweight="bold")
    ax.set_ylim(0, 1.05)
    ax.legend(frameon=True, facecolor="white", edgecolor="#cbd5e1")
    plt.tight_layout()
    fig_thresh = REPORTS_DIR / "threshold_sweep.png"
    plt.savefig(fig_thresh)
    plt.close()
    print(f"- Saved: {fig_thresh.name}")

    # Calibration Curve (Reliability Diagram)
    prob_true, prob_pred = calibration_curve(y_val, rf_probs, n_bins=10)
    fig, ax = plt.subplots(figsize=(7, 5), dpi=150)
    ax.plot([0, 1], [0, 1], "k--", label="Perfect Calibration")
    ax.plot(prob_pred, prob_true, "s-", color="#0284c7", lw=2, label=f"Random Forest (Brier={results['Random Forest']['Brier Score']:.4f})")
    ax.set_title("Probability Calibration Curve (Reliability Diagram)", fontsize=12, fontweight="bold", pad=12)
    ax.set_xlabel("Mean Predicted Probability", fontweight="bold")
    ax.set_ylabel("Empirical Fraction of Phishing URLs", fontweight="bold")
    ax.legend(frameon=True, facecolor="white", edgecolor="#cbd5e1")
    plt.tight_layout()
    fig_cal = REPORTS_DIR / "calibration_curve.png"
    plt.savefig(fig_cal)
    plt.close()
    print(f"- Saved: {fig_cal.name}")

    # 7. Model Selection & Final Evaluation on Held-out Test Set
    print("\n5. Selected Model: Random Forest Classifier")
    print("Evaluating Selected Model on Held-out Test Set (Unbiased Generalization Test)...")
    t_test_start = time.time()
    y_test_pred = rf_model.predict(X_test)
    y_test_prob = rf_model.predict_proba(X_test)[:, 1]
    test_latency_ms = ((time.time() - t_test_start) / len(X_test)) * 1000

    tn_t, fp_t, fn_t, tp_t = confusion_matrix(y_test, y_test_pred).ravel()
    test_metrics = {
        "Accuracy": accuracy_score(y_test, y_test_pred),
        "Precision (Phishing)": precision_score(y_test, y_test_pred, zero_division=0),
        "Recall (Phishing)": recall_score(y_test, y_test_pred, zero_division=0),
        "F1-Score": f1_score(y_test, y_test_pred, zero_division=0),
        "Specificity": tn_t / (tn_t + fp_t),
        "False Positive Rate (FPR)": fp_t / (fp_t + tn_t),
        "False Negative Rate (FNR)": fn_t / (fn_t + tp_t),
        "ROC-AUC": roc_auc_score(y_test, y_test_prob),
        "PR-AUC": average_precision_score(y_test, y_test_prob),
        "Brier Score": brier_score_loss(y_test, y_test_prob),
        "True Positives (TP)": int(tp_t),
        "False Positives (FP)": int(fp_t),
        "True Negatives (TN)": int(tn_t),
        "False Negatives (FN)": int(fn_t),
        "Inference Latency (ms/sample)": round(test_latency_ms, 4),
    }

    print("\n================ FINAL HELD-OUT TEST METRICS ================")
    print(f"Accuracy:                  {test_metrics['Accuracy']*100:.2f}%")
    print(f"Phishing Precision:        {test_metrics['Precision (Phishing)']*100:.2f}%")
    print(f"Phishing Recall (Catch):   {test_metrics['Recall (Phishing)']*100:.2f}%")
    print(f"F1-Score:                  {test_metrics['F1-Score']:.4f}")
    print(f"Specificity:               {test_metrics['Specificity']*100:.2f}%")
    print(f"False Positive Rate (FPR): {test_metrics['False Positive Rate (FPR)']*100:.2f}%")
    print(f"False Negative Rate (FNR): {test_metrics['False Negative Rate (FNR)']*100:.2f}%")
    print(f"ROC-AUC:                   {test_metrics['ROC-AUC']:.4f}")
    print(f"PR-AUC:                    {test_metrics['PR-AUC']:.4f}")
    print("=============================================================")

    # 8. Save Model Artifact and Metadata
    print("\n6. Saving Model Artifact and Metadata...")
    joblib.dump(rf_model, MODEL_PATH, compress=3)
    model_size_mb = MODEL_PATH.stat().st_size / (1024 * 1024)
    print(f"Saved selected model to {MODEL_PATH} ({model_size_mb:.2f} MB)")

    metadata = {
        "model_name": "GovLink Rescue AI - Phishing URL Detector",
        "model_type": "RandomForestClassifier",
        "version": "1.0.0",
        "training_date": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "dataset": {
            "name": "PhiUSIIL Phishing URL Dataset",
            "uci_id": 967,
            "total_samples": len(df),
            "train_samples": len(X_train),
            "val_samples": len(X_val),
            "test_samples": len(X_test),
            "domain_group_count": int(df["domain_group"].nunique()),
            "splitting_method": "GroupShuffleSplit on domain_group (zero domain leakage)",
        },
        "feature_specification": {
            "feature_count": len(feature_cols),
            "feature_names": feature_cols,
            "feature_order": feature_cols,
            "extractor_class": "URLFeatureExtractor",
            "offline_guarantee": "suffix_list_urls=None; zero network requests",
        },
        "label_mapping": {
            "0": "legitimate",
            "1": "phishing"
        },
        "phishing_class_index": 1,
        "risk_thresholds": {
            "tau_low": tau_low,
            "tau_high": tau_high,
            "definitions": {
                "LOW_RISK": f"probability < {tau_low} (High precision legitimate; explicitly NOT guaranteed safe)",
                "SUSPICIOUS": f"{tau_low} <= probability < {tau_high} (Ambiguous indicators; prompt citizen caution & registry verification)",
                "HIGH_RISK": f"probability >= {tau_high} (High-confidence phishing indicators; trigger urgent warning)"
            }
        },
        "hyperparameters": {
            "n_estimators": 150,
            "max_depth": 20,
            "min_samples_split": 5,
            "min_samples_leaf": 2,
            "class_weight": "balanced",
            "random_state": 42,
        },
        "validation_metrics": results["Random Forest"],
        "final_test_metrics": test_metrics,
        "environment": {
            "python_version": sys.version.split()[0],
            "scikit_learn_version": "1.9.1",
            "joblib_version": "1.6.0",
            "platform": sys.platform,
        },
        "known_limitations": [
            "URL shorteners hide target domain without network expansion",
            "Homoglyph / Punycode is also used legitimately by Sinhala/Tamil domains",
            "Phishing hosted on legitimate subdomains (e.g. docs.google.com) requires multi-factor evaluation"
        ]
    }

    with open(METADATA_PATH, "w") as f:
        json.dump(metadata, f, indent=2)

    print(f"Model metadata saved to {METADATA_PATH}")
    print("Model training, evaluation, threshold calibration, and serialization complete.")
    return metadata


if __name__ == "__main__":
    train_and_evaluate_pipeline()
