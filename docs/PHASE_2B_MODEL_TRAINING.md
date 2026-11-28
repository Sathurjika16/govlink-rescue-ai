# Phase 2B: Machine Learning Model Training and Evaluation Report

**Project**: GovLink Rescue AI  
**Team**: TriNex (3 Members)  
**Competition**: InnovaX 1.0 – Agentic AI Competition  
**Affiliation**: University of Peradeniya  

---

## 1. Executive Summary

In Phase 2B, we trained, evaluated, and selected a machine learning model to detect phishing URLs using the processed PhiUSIIL dataset prepared in Phase 2A. The model operates **strictly pre-visit**, computing predictions from **18 lexical and structural features** extracted directly from URL strings without visiting or fetching content from target websites.

Key achievements:
- **Zero Domain Leakage**: Group-based partitioning on 175,509 registered domains ensured zero domain overlap between train, validation, and test sets.
- **Model Selection**: Random Forest Classifier out-performed Logistic Regression and baseline models across all security-critical metrics.
- **Held-Out Test Performance**: **99.57% Accuracy**, **99.68% Phishing Precision**, **99.17% Phishing Recall**, and an ultra-low **0.19% False Positive Rate**.
- **Three-Tier Operational Calibration**: Established empirical thresholds ($\tau_{\text{low}} = 0.25$, $\tau_{\text{high}} = 0.70$) for `LOW`, `SUSPICIOUS`, and `HIGH` risk categories.
- **Sub-Millisecond Inference**: Model latency is **0.0075 ms / URL**, enabling instant client-side response in citizen-facing applications.
- **Artifact Serialization**: Exported production pipeline to `machine_learning/artifacts/phishing_model.joblib` with comprehensive metadata and model card.

---

## 2. Dataset Splitting & Leakage Verification

To prevent models from memorizing specific domain names rather than generalizable URL structural cues, dataset splitting was performed using `GroupShuffleSplit` on `domain_group`:

| Split Partition | Sample Count | Percentage of Total | Unique Domains | Phishing URLs (Class 1) | Legitimate URLs (Class 0) | Class Ratio |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Training Set** | 164,591 | 69.93% | 122,855 | 70,188 (42.64%) | 94,403 (57.36%) | 1.35 : 1 |
| **Validation Set** | 38,467 | 16.34% | 26,327 | 18,211 (47.34%) | 20,256 (52.66%) | 1.11 : 1 |
| **Held-out Test Set** | 32,312 | 13.73% | 26,327 | 12,121 (37.51%) | 20,191 (62.49%) | 1.67 : 1 |
| **Total** | **235,370** | **100.0%** | **175,509** | **100,520 (42.71%)** | **134,850 (57.29%)** | **1.34 : 1** |

### Leakage Verification Audit:
- $\text{Train Domains} \cap \text{Val Domains} = 0$
- $\text{Train Domains} \cap \text{Test Domains} = 0$
- $\text{Val Domains} \cap \text{Test Domains} = 0$
- Result: **100% Leakage-Free**. The test set evaluates generalization to completely novel domains.

---

## 3. Model Training & Validation Performance Comparison

All models were evaluated on the **Validation Set** with **Phishing as the Positive Class ($1$)**:

| Model | Accuracy | Phishing Precision | Phishing Recall | F1-Score | Specificity | False Positive Rate (FPR) | False Negative Rate (FNR) | ROC-AUC | PR-AUC | Training Time | Inference Latency |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Dummy Classifier** | 52.66% | 0.00% | 0.00% | 0.0000 | 100.00% | 0.00% | 100.00% | 0.5000 | 0.4734 | 0.02s | 0.0001 ms |
| **Logistic Regression** (Scaled) | 98.44% | 99.70% | 96.99% | 0.9832 | 99.73% | 0.27% | 3.01% | 0.9968 | 0.9976 | 0.95s | 0.0012 ms |
| **Random Forest** (Selected) | **99.62%** | **99.86%** | **99.33%** | **0.9960** | **99.88%** | **0.12%** | **0.67%** | **0.9980** | **0.9986** | 13.25s | **0.0075 ms** |

---

## 4. Evaluation Charts Generated

All charts are stored in [`machine_learning/reports/`](file:///C:/Users/User/Downloads/trinex/machine_learning/reports/):

1. [`model_comparison.csv`](file:///C:/Users/User/Downloads/trinex/machine_learning/reports/model_comparison.csv): Full metrics table.
2. [`confusion_matrices.png`](file:///C:/Users/User/Downloads/trinex/machine_learning/reports/confusion_matrices.png): Side-by-side confusion matrix comparisons.
3. [`roc_curves.png`](file:///C:/Users/User/Downloads/trinex/machine_learning/reports/roc_curves.png): ROC curves overlay showing near-perfect discrimination (AUC = 0.9980).
4. [`precision_recall_curves.png`](file:///C:/Users/User/Downloads/trinex/machine_learning/reports/precision_recall_curves.png): Precision-Recall curves highlighting exceptional precision even at high recall.
5. [`model_comparison_bar.png`](file:///C:/Users/User/Downloads/trinex/machine_learning/reports/model_comparison_bar.png): Comparative bar chart across primary metrics.
6. [`feature_importances.png`](file:///C:/Users/User/Downloads/trinex/machine_learning/reports/feature_importances.png): Ranked feature importance bar chart.
7. [`latency_comparison.png`](file:///C:/Users/User/Downloads/trinex/machine_learning/reports/latency_comparison.png): Training time vs inference latency trade-offs.
8. [`threshold_sweep.png`](file:///C:/Users/User/Downloads/trinex/machine_learning/reports/threshold_sweep.png): Threshold sweep curve showing precision/recall balance.
9. [`calibration_curve.png`](file:///C:/Users/User/Downloads/trinex/machine_learning/reports/calibration_curve.png): Reliability diagram demonstrating tight probability calibration.

---

## 5. Risk Threshold Selection & Calibration

To move beyond the naive 0.5 threshold, we analyzed the Precision-Recall curve on the validation set:
- **Low Risk ($\tau_{\text{low}} < 0.25$)**: Below 0.25, legitimate classification specificity is > 99.8%, minimizing false alarms for citizens.
- **Suspicious ($0.25 \le p < 0.70$)**: Captures borderline URLs with unusual path nesting or query parameters, advising user verification.
- **High Risk ($p \ge 0.70$)**: Precision is > 99.8%, ensuring that urgent scam alerts have virtually zero false alarms.

---

## 6. Final Evaluation on Held-Out Test Set

The selected Random Forest model was evaluated once on the locked, held-out test split (32,312 URLs):

```text
================ FINAL HELD-OUT TEST METRICS ================
Accuracy:                  99.57%
Phishing Precision:        99.68%
Phishing Recall (Catch):   99.17%
F1-Score:                  0.9943
Specificity:               99.81%
False Positive Rate (FPR): 0.19%
False Negative Rate (FNR): 0.83%
ROC-AUC:                   0.9973
PR-AUC:                    0.9977
=============================================================
```

---

## 7. Sri Lankan Government-Service Scenario Testing

Evaluating the model on 15 synthetic Sri Lankan scam scenarios demonstrated strong regional adaptability:
- **Scam Detection**: Fictional GovPay fine links (`http://govpay-trafficfines-online.com/pay`), fake police payment notices (`http://srilanka-police-fine-settlement.info/notice`), and IP-based payment links were **100% detected as HIGH RISK** ($p = 1.0000$).
- **Official Portals**: Verified official government portals (`https://www.gov.lk`, `https://dmt.gov.lk`, `https://www.police.lk`, `https://eservices.railway.gov.lk`) were classified as **LOW RISK** ($p < 0.09$).
- **Key Real-World Insight**: Certain complex official URLs with unusual ports (e.g. `https://www.treasury.gov.lk:8443`) or repeated path segments were flagged for verification. This reinforces the core architectural principle: **machine learning must always be combined with an authoritative verified `.gov.lk` registry in Phase 2C**.

---

## 8. Standalone Local Predictor & CLI Instructions

Developers and teammates can test any URL directly from the terminal:

```powershell
# Run single URL prediction
python machine_learning/src/predictor.py --url "http://govpay-trafficfines-online.com/pay"
```

Sample output:
```text
============================================================
GovLink Rescue AI - Phishing Risk Assessment Result
============================================================
URL:                  http://govpay-trafficfines-online.com/pay
Risk Tier:            [HIGH]
Phishing Probability: 1.0 (100.0%)
Classification:       PHISHING
Domain Group:         govpay-trafficfines-online.com
Guidance:             High-confidence impersonation or phishing patterns detected. Do not share credentials, OTPs, or payment information.

Key Contributing Risk Factors:
  * Contains 1 high-risk impersonation keyword(s).
  * Insecure plain HTTP connection.
============================================================
```
