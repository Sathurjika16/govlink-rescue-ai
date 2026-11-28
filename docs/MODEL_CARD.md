# Model Card: GovLink Rescue AI - Phishing URL Detector

**Model Name**: GovLink Rescue AI - Phishing URL Classifier  
**Model Version**: `1.0.0`  
**Team**: TriNex (3 Members) | InnovaX 1.0 – Agentic AI Competition  
**Affiliation**: University of Peradeniya  
**Model Date**: November 2026  
**License**: Open-Source / Academic Competition Use  

---

## 1. Model Overview

- **Architecture**: Random Forest Classifier (`RandomForestClassifier`, 150 estimators, max depth 20, class-weight balanced).
- **Task**: Binary classification of web addresses (URLs) as **Phishing** (`1`) or **Legitimate** (`0`).
- **Input Representation**: 18 numeric lexical and structural features extracted purely from raw URL strings without network requests.
- **Output**: Calibrated phishing probability $p \in [0.0, 1.0]$, binary prediction, and a three-tier operational risk classification (`LOW`, `SUSPICIOUS`, `HIGH`).

---

## 2. Intended Use & Target Users

- **Primary Intended Use**: Fast, pre-visit risk estimation for Sri Lankan citizens who receive suspicious SMS, WhatsApp, or email messages impersonating government services (e.g. fake GovPay traffic fine notices, forged police citations, ministry portals).
- **Target Users**: Sri Lankan citizens, cybersecurity first responders, and civic protection platforms.
- **Intended Deployment**: Integrated into GovLink Rescue AI backend to evaluate citizen queries before displaying recovery playbooks.
- **Out-of-Scope & Prohibited Uses**:
  - The model must **never** be used as an infallible authority. A `LOW` risk prediction does **not** guarantee a website is safe.
  - The model must **not** replace authoritative government domain registries or digital signature verification.
  - The model must **not** be deployed with active web crawlers that visit suspected phishing servers.

---

## 3. Training & Validation Data

- **Source Dataset**: PhiUSIIL Phishing URL Dataset (UCI ID 967; Prasad & Chandra, 2024).
- **Total Processed Dataset**: 235,370 unique URLs (134,850 legitimate, 100,520 phishing).
- **Data Partitioning (Group-Based)**:
  - **Training Set (69.93%)**: 164,591 samples across 122,855 unique registered domains.
  - **Validation Set (16.34%)**: 38,467 samples across 26,327 unique registered domains.
  - **Held-out Test Set (13.73%)**: 32,312 samples across 26,327 unique registered domains.
- **Data Leakage Prevention**: Strict `GroupShuffleSplit` on `domain_group` guarantees **zero domain overlap** between train, validation, and test splits ($\text{Train} \cap \text{Val} = \emptyset$, $\text{Train} \cap \text{Test} = \emptyset$, $\text{Val} \cap \text{Test} = \emptyset$).

---

## 4. Evaluation Metrics (Phishing as Positive Class)

Evaluated on the **completely held-out, domain-disjoint test set** (32,312 samples):

| Metric | Score | Practical Cybersecurity Meaning |
| :--- | :--- | :--- |
| **Accuracy** | **99.57%** | Overall fraction of test URLs classified correctly |
| **Phishing Precision** | **99.68%** | Out of all URLs flagged as phishing, 99.68% were real phishing (very low false alarm rate) |
| **Phishing Recall** | **99.17%** | Caught 99.17% of all phishing attacks in unseen domains (miss rate < 0.83%) |
| **F1-Score** | **0.9943** | Harmonic mean of precision and recall |
| **Specificity** | **99.81%** | Ability to correctly recognize legitimate websites |
| **False Positive Rate (FPR)** | **0.19%** | Rate at which legitimate sites are mistakenly flagged as scams |
| **False Negative Rate (FNR)** | **0.83%** | Rate of failing to detect phishing links |
| **ROC-AUC** | **0.9973** | Overall discriminative trade-off across all probability thresholds |
| **PR-AUC** | **0.9977** | Precision-Recall Area Under Curve |
| **Inference Latency** | **0.0075 ms / URL** | High throughput (>130,000 URLs / second on CPU) |

---

## 5. Three-Tier Operational Risk Thresholds

Selected via empirical threshold sweeping and probability calibration on the validation set:

| Risk Tier | Probability Range | Operational Interpretation & Citizen Guidance |
| :--- | :--- | :--- |
| **LOW RISK** | $p < 0.25$ | No obvious structural phishing signals detected. *(Explicit disclaimer: Not guaranteed safe; always verify via official registries).* |
| **SUSPICIOUS** | $0.25 \le p < 0.70$ | Ambiguous indicators (e.g. non-standard port, unusual subdomain depth). Citizen is advised to proceed with caution and verify. |
| **HIGH RISK** | $p \ge 0.70$ | High-confidence scam patterns (IP host, typosquatting, phishing keywords). Citizen is warned immediately not to share credentials or funds. |

---

## 6. Top Predictive Features (Random Forest MDI)

1. `url_length`: Overall length of the URL (phishing links skew significantly longer).
2. `num_dots`: Excessive subdomain nesting (e.g. `govpay.traffic-fine.com`).
3. `suspicious_keyword_count`: Presence of terms like `verify`, `login`, `govpay`, `fine`, `police`.
4. `digit_ratio`: Numeric density in hostnames and paths.
5. `is_ip_address`: Raw IPv4/IPv6 hostnames.
6. `has_punycode`: Internationalized Domain Names (`xn--`) used in homograph impersonation.

---

## 7. Known Limitations & Caveats

1. **URL Shorteners**: URL shorteners (`bit.ly`, `tinyurl.com`) conceal their real destination. Because the model strictly operates offline without network expansion, shortened links must be handled with dedicated warnings or expansion layers.
2. **Homoglyphs with Official Local Scripts**: Legitimate Sri Lankan domains in Sinhala (`.ලංකා`) and Tamil (`.இலங்கை`) also utilize Punycode encoding. The model is trained not to treat Punycode alone as a definitive marker.
3. **Phishing on Reputable Hosting**: When phishers abuse legitimate services (e.g., Google Forms, Notion, Firebase), the domain is technically legitimate; the model relies on path depth, keywords, and query tokens to detect such attacks.
4. **Defense in Depth**: Machine learning risk estimation is one layer in GovLink Rescue AI's defense-in-depth architecture. It must be paired with the official `.gov.lk` registry and exposure playbooks.
