# Phase 2A: Dataset Preparation and URL Feature Extraction Specification

**Project**: GovLink Rescue AI  
**Team**: TriNex (3 Members)  
**Competition**: InnovaX 1.0 – Agentic AI Competition  
**Affiliation**: University of Peradeniya  

---

## 1. Dataset Source & Official Citation

- **Dataset Name**: PhiUSIIL Phishing URL Dataset
- **Repository**: UCI Machine Learning Repository
- **Dataset ID**: 967
- **Official URL**: [https://archive.ics.uci.edu/dataset/967](https://archive.ics.uci.edu/dataset/967)
- **Official DOI**: `https://doi.org/10.24432/C5TM76`
- **Citation**:
  > Prasad, A., & Chandra, S. (2024). *PhiUSIIL Phishing URL (Website)*. UCI Machine Learning Repository.

---

## 2. Dataset Inspection & Benchmark Verification

The raw dataset was downloaded and verified against official published benchmarks:

| Metric | Official Specification | Downloaded & Verified Value | Match Status |
| :--- | :--- | :--- | :--- |
| **Total Samples** | 235,795 | **235,795** | **Exact Match** |
| **Legitimate URLs (Class 1)** | 134,850 (57.19%) | **134,850** | **Exact Match** |
| **Phishing URLs (Class 0)** | 100,945 (42.81%) | **100,945** | **Exact Match** |
| **Published Columns** | 54 features (+ ID, URL) | **56 columns** | **Verified** |
| **Missing Values** | 0 cells across all columns | **0** | **Clean** |
| **Raw In-Memory Size** | ~120 MB | **120.07 MB** | **Verified** |

### Duplicate & Integrity Audit:
- **Total URL records**: 235,795
- **Unique URLs**: 235,370
- **Duplicate URL occurrences**: 425 (0.18%)
- **Conflicting labels**: **0** (All duplicate URL instances possess consistent class labels).

---

## 3. Data Leakage & Unsafe Feature Audit

The raw PhiUSIIL dataset contains 54 published features. However, a strict security audit revealed that many published features violate the core project objective:

> *"The system must analyse suspicious URLs without opening, visiting or downloading content from the corresponding websites."*

### Excluded Feature Categories:

1. **Post-Visit HTML Content Features**:
   - `HasTitle`, `Title`, `DomainTitleMatchScore`, `URLTitleMatchScore`, `HasDescription`, `NoOfiFrame`, `HasExternalFormSubmit`, `NoOfImage`, `HasCSS`, `HasJS`, etc.
   - *Reason for Exclusion*: Requires issuing an HTTP request, executing potential exploit payloads, or rendering attacker-controlled JavaScript. This is unsafe for citizen protection.
2. **External Reputation & Third-Party Service Features**:
   - `PageRank`, `GoogleIndex`, `AlexaRank`, `WebTraffic`, `DomainAge` (Whois).
   - *Reason for Exclusion*: Introduces latency, external API costs, rate-limiting, and severe temporal distribution shift (newly registered phishing domains may not have PageRank, but neither do brand-new legitimate services).
3. **Target / Label Leaking Features**:
   - Features directly derived from known phishing feed classifications.

### Architectural Decision:
GovLink Rescue AI discards all 54 pre-computed columns and extracts **18 pure lexical and structural features** directly from raw URL strings using our custom, strictly offline `URLFeatureExtractor`.

---

## 4. Complete List of 18 Selected URL Features

Every feature is computed pre-visit and is 100% numeric:

| # | Feature Name | Definition | Calculation Method | Security Purpose | Known Limitations |
| :- | :--- | :--- | :--- | :--- | :--- |
| 1 | `url_length` | Total character count of URL | `len(url)` | Phishing URLs embed long tracking tokens or deceptive subdomains | Complex query strings on legitimate e-commerce sites can also be long |
| 2 | `hostname_length` | Character count of hostname | `len(hostname)` | Detects deceptive long hostnames used in typosquatting | Some legitimate government domains have descriptive long names |
| 3 | `path_length` | Character count of URL path | `len(path)` | Phishing kits frequently hide in deep nested directory paths | Semantic RESTful APIs generate long paths legitimately |
| 4 | `query_length` | Character count of query string | `len(query)` | Attackers pass victim identifiers in base64 parameters | Analytics, search engines, and tracking URLs use long query strings |
| 5 | `num_dots` | Total count of dot (`.`) characters | `url.count('.')` | Excessive dots indicate multi-level subdomain spoofing | Legitimate file downloads (.tar.gz, .html) also have multiple dots |
| 6 | `num_hyphens` | Total count of hyphen (`-`) characters | `url.count('-')` | Hyphens are common in typosquatting (e.g. `gov-pay-police`) | Legitimate news and blog slugs use kebab-case extensively |
| 7 | `num_digits` | Total count of numeric digits | `sum(c.isdigit())` | High digit counts appear in DGA domains and session tokens | Product IDs and order confirmation URLs legitimately include numbers |
| 8 | `num_subdomains` | Count of subdomains preceding domain | `len(subdomain.split('.'))` | Detects spoofed brand names hosted on free cloud services | Corporate CDNs and regional clouds use deep subdomains legitimately |
| 9 | `num_special_chars` | Count of special characters | Set `@?=&%_+~#!$*,` | Attackers use special characters to obfuscate targets and pass tokens | Complex web queries naturally contain query delimiters (`&`, `=`) |
| 10 | `digit_ratio` | Numeric digit proportion in URL | `num_digits / url_length` | Measures numeric density; high ratio signals machine-generated URLs | Short URLs containing an ID can have high digit ratios without being malicious |
| 11 | `is_ip_address` | Binary flag for IP hostname | `ipaddress.ip_address(host)` | Official government services never use raw IP addresses | Local network devices (routers, IoT) legitimately use IP addresses |
| 12 | `has_https` | Binary flag for HTTPS scheme | `scheme == 'https'` | Captures protocol encryption | Phishers now use free Let's Encrypt certificates; HTTPS does NOT mean safe |
| 13 | `has_explicit_port` | Binary flag for non-standard port | `port not in (80, 443)` | Attackers host phishing servers on non-standard ports (:8080, :8443) | Internal enterprise dashboards and development servers use explicit ports |
| 14 | `has_user_info` | Binary flag for credentials in URL | `username or password` | Historical credential spoofing trick (`http://bank.com@evil.com`) | Rare internal scripts or basic auth webhooks use userinfo |
| 15 | `num_query_params` | Count of query parameters | `len(parse_qsl(query))` | Phishing kits use multi-parameter tracking and redirection | E-commerce filters and search engines legitimately use many query parameters |
| 16 | `has_url_encoding` | Binary flag for percent-encoding | Regex `%[0-9a-fA-F]{2}` | Attackers encode sensitive characters to evade basic keyword filters | Standard URLs legitimately encode spaces (`%20`) and non-ASCII characters |
| 17 | `has_punycode` | Binary flag for Punycode (`xn--`) | `'xn--' in hostname` | Detects Internationalized Domain Name (IDN) homograph attacks | Legitimate local language websites (Sinhala/Tamil) use Punycode validly |
| 18 | `suspicious_keyword_count` | Count of scam keywords in URL | Matching `verify`, `login`, `govpay`, `fine`, `police`, etc. | Detects semantic lures used in Sri Lankan government impersonation | Legitimate login pages and government portals also contain these keywords |

---

## 5. Data Cleaning & Preprocessing Summary

1. **Missing Values**: 0 missing URLs were found.
2. **Conflicting Labels**: 0 conflicting labels were detected.
3. **Deduplication**: 425 exact duplicate URLs were removed, preserving the first unique occurrence.
4. **Final Sample Count**: **235,370 unique URLs**:
   - **Legitimate (Class 1)**: 134,850 (57.29%)
   - **Phishing (Class 0)**: 100,520 (42.71%)
5. **Domain Group Extraction (Leakage Prevention)**:
   - Extracted **175,509 unique registered domains** (`domain_group`).
   - Prepared strictly for `GroupKFold` or `GroupShuffleSplit` in Phase 2B so URLs from the same domain are never split across train and test sets.
   - **Domain groups and raw URLs are excluded from model input features**.
6. **Processed Dataset Locations**:
   - Parquet: `machine_learning/data/processed/phiusiil_processed.parquet` (9.37 MB)
   - Compressed CSV: `machine_learning/data/processed/phiusiil_processed.csv.gz` (5.29 MB)

---

## 6. Visualizations Generated

- [`class_distribution.png`](file:///C:/Users/User/Downloads/trinex/machine_learning/analysis/figures/class_distribution.png): Bar chart comparing Phishing (100,945) vs Legitimate (134,850).
- [`url_length_distribution.png`](file:///C:/Users/User/Downloads/trinex/machine_learning/analysis/figures/url_length_distribution.png): Probability density distribution showing phishing URLs skew significantly longer.
- [`selected_features_distribution.png`](file:///C:/Users/User/Downloads/trinex/machine_learning/analysis/figures/selected_features_distribution.png): Boxplots comparing dots, hyphens, digits, and overall length.

---

## 7. Instructions for Reproducing Phase 2A Results

```powershell
# 1. Activate backend virtual environment
cd C:\Users\User\Downloads\trinex
.\backend\venv\Scripts\Activate.ps1

# 2. Download raw PhiUSIIL dataset
python machine_learning/scripts/download_dataset.py

# 3. Run exploratory inspection & generate figures
python machine_learning/scripts/inspect_dataset.py

# 4. Run preprocessing & feature extraction pipeline
python machine_learning/scripts/preprocess_dataset.py

# 5. Run automated unit tests (22/22 passing)
python -m pytest backend/tests -v
```

---

## 8. Plan for Phase 2B (Model Training & Evaluation)

1. Implement `GroupKFold` / `GroupShuffleSplit` on `domain_group` to ensure robust, leak-free evaluation.
2. Train baseline interpretable models: **Logistic Regression** and **Random Forest**.
3. Evaluate Precision, Recall, F1-Score, and False Positive Rate on unseen domain groups.
4. Export the production inference model artifact (`joblib`) and connect it to the FastAPI prediction endpoint.
