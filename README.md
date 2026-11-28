# GovLink Rescue AI 🛡️🇱🇰

> **InnovaX 1.0 Agentic AI Competition**  
> **Team Name**: TriNex (3 Members)  
> **Affiliation**: University of Peradeniya  

An agentic AI web application designed to protect Sri Lankan citizens from government-service impersonation scams (e.g. fraudulent GovPay traffic fines, fake police notices, spoofed ministry portals). The system verifies official services, evaluates citizen exposure risks, and autonomously coordinates personalized recovery playbooks.

---

## 🏗️ Technology Stack

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **Frontend** | React 19, Vite, Tailwind CSS v4, JavaScript | Responsive, accessible citizen-facing dashboard & URL scanner |
| **Backend** | Python 3.13, FastAPI, Uvicorn, Pydantic v2 | High-performance asynchronous REST API, validation & model inference |
| **Testing** | Pytest, HTTPX | Automated unit, schema, boundary, and offline security testing |
| **Machine Learning** | Scikit-learn, Pandas, NumPy, Joblib | Pre-visit URL feature extraction & Random Forest risk classification |
| **Evidence Verification** | Evidence-Backed JSON Registry, Pydantic v2 | Exact hostname, service claim, and statutory procedure verification |
| **Agentic AI** *(Phase 4)* | Python Finite State Machine, Rule Engine | Goal-oriented recovery orchestration, closed-loop replanning & tools |
| **Recovery Playbooks** | 12 Evidence-Backed Sri Lankan Playbooks | CERT 101, Police 119/CID, CBSL, LankaPay, GIC 1919 procedures |
| **Database** *(Phase 5)* | SQLite, SQLAlchemy | Persistent storage for incident logs and recovery states |
| **Languages** | English, Sinhala (සිංහල), Tamil (தமிழ்) | Trilingual support for nationwide accessibility |

---

## 📁 Project Structure

```text
trinex/
├── .gitignore                   # Multi-stack ignore rules (Python, Node, SQLite, OS)
├── README.md                    # Project documentation & setup instructions
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              # FastAPI application entry point with CORS & Lifespan
│   │   ├── core/
│   │   │   ├── __init__.py
│   │   │   └── config.py        # Environment settings & CORS origin policies
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   └── v1/
│   │   │       ├── __init__.py
│   │   │       ├── health.py    # Health-check route (/api/v1/health)
│   │   │       └── scan.py      # Phishing scan route (/api/v1/scan-url)
│   │   ├── models/              # Reserved for SQLAlchemy models (Phase 3)
│   │   │   └── __init__.py
│   │   ├── schemas/             # Pydantic validation & response schemas
│   │   │   ├── __init__.py
│   │   │   ├── health.py
│   │   │   └── scan.py          # Request & response schemas for URL scanner
│   │   ├── services/            # Business logic
│   │   │   ├── __init__.py
│   │   │   ├── url_feature_extractor.py
│   │   │   └── phishing_service.py # Cached ML prediction singleton & readiness
│   │   └── agent/               # Reserved for recovery state machine (Phase 3)
│   │       └── __init__.py
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── test_health.py       # Pytest health-check test suite (3 tests)
│   │   ├── test_feature_extraction.py # 19 unit tests for URL-only feature extraction
│   │   ├── test_model_prediction.py   # 9 tests for model prediction pipeline
│   │   └── test_scan_api.py     # 20 tests for FastAPI scan endpoints & security
│   ├── requirements.txt         # Pinned backend & ML dependencies
│   └── venv/                    # Isolated Python virtual environment (ignored by Git)
├── machine_learning/            # Phishing Detection ML Pipeline
│   ├── artifacts/
│   │   ├── phishing_model.joblib # Serialized 150-tree Random Forest pipeline (2.27 MB)
│   │   └── model_metadata.json  # Complete hyperparameter & evaluation metadata
│   ├── data/
│   │   ├── raw/                 # PhiUSIIL raw dataset (gitignored)
│   │   └── processed/           # Processed parquet & csv.gz feature datasets (gitignored)
│   ├── analysis/
│   │   ├── figures/             # Class, length, and feature distribution plots
│   │   └── inspection_report.json # Dataset exploratory analysis metrics
│   ├── reports/                 # Evaluation figures, calibration, and scenario reports
│   ├── scripts/
│   │   ├── download_dataset.py  # Reproducible UCI dataset downloader
│   │   ├── inspect_dataset.py   # Exploratory inspection & chart generator
│   │   ├── preprocess_dataset.py# Cleaning & 18-feature extraction pipeline
│   │   ├── split_dataset.py     # Leakage-free GroupShuffleSplit on domains
│   │   ├── train_and_evaluate.py# Training, comparison, calibration, serialization
│   │   └── evaluate_sri_lankan_scenarios.py # 15 synthetic Sri Lankan scam tests
│   └── src/
│       ├── __init__.py
│       ├── feature_extractor.py # Reusable offline URLFeatureExtractor module
│       └── predictor.py         # Production-ready offline PhishingURLPredictor
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── assets/
│   │   ├── components/
│   │   │   ├── URLScanner.jsx         # Interactive URL scanner card
│   │   │   ├── RiskResult.jsx         # Non-clickable result display & reset
│   │   │   ├── RiskMeter.jsx          # Visual risk score gauge & legend
│   │   │   ├── RiskIndicatorList.jsx  # Observed lexical indicators & disclaimer
│   │   │   ├── SafetyGuidance.jsx     # Actionable citizen advisory banner
│   │   │   └── ModelInfoBadge.jsx     # Model metadata & verification boundary
│   │   ├── services/
│   │   │   └── api.js                 # API client with timeout & error handling
│   │   ├── App.jsx              # Landing dashboard with scanner & status grid
│   │   ├── App.css
│   │   ├── index.css            # Tailwind CSS v4 root stylesheet
│   │   └── main.jsx             # React entry point
│   ├── .env.example             # Documents VITE_API_BASE_URL
│   ├── index.html
│   ├── package.json             # Frontend scripts and dependencies
│   └── vite.config.js           # Vite configuration with Tailwind CSS plugin
└── docs/                        # Specifications, reports, model cards, and architecture
    ├── PHASE_2A_DATASET_AND_FEATURES.md
    ├── PHASE_2B_MODEL_TRAINING.md
    ├── PHASE_2C_INTEGRATION.md
    └── MODEL_CARD.md
```

---

## 🚀 Quickstart Guide

### Prerequisites
Before running the project, ensure you have the following installed on your machine:
- **Python**: Version 3.10 or newer (tested on Python 3.13)
- **Node.js**: Version 18 or newer (tested on Node v22.14.0)
- **Git**: Installed and configured

---

### 1. Backend Setup (FastAPI)

1. Open PowerShell / Command Prompt and navigate to the project directory:
   ```powershell
   cd C:\Users\User\Downloads\trinex
   ```

2. If the virtual environment is not already created, create it:
   ```powershell
   py -3.13 -m venv backend\venv
   ```

3. Activate the virtual environment:
   - **Windows (PowerShell)**:
     ```powershell
     .\backend\venv\Scripts\Activate.ps1
     ```
   - **Windows (CMD)**:
     ```cmd
     backend\venv\Scripts\activate.bat
     ```

4. Install dependencies:
   ```powershell
   pip install -r backend\requirements.txt
   ```

5. Launch the FastAPI development server from the project root:
   ```powershell
   .\backend\venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --reload --host 127.0.0.1 --port 8000
   ```

6. Open your browser and test the endpoints:
   - **Interactive API Documentation (Swagger)**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
   - **Alternative Documentation (ReDoc)**: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)
   - **Health Check Endpoint**: [http://127.0.0.1:8000/api/v1/health](http://127.0.0.1:8000/api/v1/health)
   - **Model Readiness Probe**: [http://127.0.0.1:8000/api/v1/scan-url/readiness](http://127.0.0.1:8000/api/v1/scan-url/readiness)
   - **URL Scan Endpoint**: `POST http://127.0.0.1:8000/api/v1/scan-url`

---

### 2. Frontend Setup (React + Vite + Tailwind CSS)

1. Open a new terminal window and navigate to the `frontend` folder:
   ```powershell
   cd C:\Users\User\Downloads\trinex\frontend
   ```

2. Install dependencies (if not already installed):
   ```powershell
   npm install
   ```

3. Start the Vite development server:
   ```powershell
   npm run dev
   ```

4. Open your browser at [http://localhost:5173](http://localhost:5173). The interface will automatically test the connection to your FastAPI backend, probe the ML model, and allow you to scan suspicious URLs immediately.

---

### 3. Running Automated Tests & Diagnostic Benchmarks

To run the complete Pytest test suite (backend health checks + URL feature extraction unit tests + model prediction tests + API scan tests + official registry verification tests + Phase 4 exposure assessment, agent state machine, playbook retrieval, planning, dynamic replanning, optimistic concurrency, and safety boundary tests):
```powershell
cd C:\Users\User\Downloads\trinex
.\backend\venv\Scripts\python.exe -m pytest backend/tests -q
```

Expected output:
```text
125 passed, 1 warning in 7.66s
```

To run the 30-scenario Agentic AI Incident Benchmark (Controlled Synthetic Scenarios):
```powershell
cd C:\Users\User\Downloads\trinex
.\backend\venv\Scripts\python.exe backend/tests/evaluate_agent_scenarios.py
```
Expected output: 30/30 Passed (100% Severity Accuracy, 100% Urgency Accuracy, Bank Customization: 29/29 (100.0% applicable) | 29/30 (96.67% overall)).

To run the 20-scenario Dynamic Replanning Benchmark:
```powershell
cd C:\Users\User\Downloads\trinex
.\backend\venv\Scripts\python.exe backend/tests/evaluate_replanning_scenarios.py
```
Expected output: 20/20 Passed (100% Dynamic Replanning Pass Rate, ~26ms average cycle latency).

To run the 3-Way Comparative Paradigm Benchmark (Baseline A vs Baseline B vs Proposed Agentic):
```powershell
cd C:\Users\User\Downloads\trinex
.\backend\venv\Scripts\python.exe backend/tests/evaluate_baseline_comparison.py
```

To verify the frontend production build:
```powershell
cd C:\Users\User\Downloads\trinex\frontend
npm run build
```

---

### 4. Running the Machine Learning Pipeline

#### A. Dataset Preparation (Phase 2A)
1. Download and verify the PhiUSIIL Phishing URL Dataset:
   ```powershell
   cd C:\Users\User\Downloads\trinex
   .\backend\venv\Scripts\python.exe machine_learning\scripts\download_dataset.py
   ```

2. Run exploratory inspection, leakage audit, and chart generation:
   ```powershell
   .\backend\venv\Scripts\python.exe machine_learning\scripts\inspect_dataset.py
   ```
   Generated charts are stored in [`machine_learning/analysis/figures/`](file:///C:/Users/User/Downloads/trinex/machine_learning/analysis/figures/).

3. Run dataset preprocessing, deduplication, and 18-feature extraction:
   ```powershell
   .\backend\venv\Scripts\python.exe machine_learning\scripts\preprocess_dataset.py
   ```
   Processed datasets are stored in `machine_learning/data/processed/` (`phiusiil_processed.parquet` and `phiusiil_processed.csv.gz`).

#### B. Model Training, Calibration & Evaluation (Phase 2B)
1. Partition dataset using domain-based group splitting (70% train, 15% val, 15% test):
   ```powershell
   .\backend\venv\Scripts\python.exe machine_learning\scripts\split_dataset.py
   ```

2. Train baseline and candidate models, generate evaluation reports, calibrate risk thresholds, and export artifact:
   ```powershell
   .\backend\venv\Scripts\python.exe machine_learning\scripts\train_and_evaluate.py
   ```
   Evaluation reports and visual charts are stored in [`machine_learning/reports/`](file:///C:/Users/User/Downloads/trinex/machine_learning/reports/). Model artifact is saved to [`machine_learning/artifacts/phishing_model.joblib`](file:///C:/Users/User/Downloads/trinex/machine_learning/artifacts/phishing_model.joblib).

3. Run local standalone URL phishing prediction CLI:
   ```powershell
   .\backend\venv\Scripts\python.exe machine_learning\src\predictor.py --url "http://govpay-trafficfines-online.com/pay"
   ```

4. Run Sri Lankan government impersonation scenario evaluation:
   ```powershell
   .\backend\venv\Scripts\python.exe machine_learning\scripts\evaluate_sri_lankan_scenarios.py
   ```

For technical reports, see [`docs/PHASE_2A_DATASET_AND_FEATURES.md`](file:///C:/Users/User/Downloads/trinex/docs/PHASE_2A_DATASET_AND_FEATURES.md), [`docs/PHASE_2B_MODEL_TRAINING.md`](file:///C:/Users/User/Downloads/trinex/docs/PHASE_2B_MODEL_TRAINING.md), [`docs/PHASE_2C_INTEGRATION.md`](file:///C:/Users/User/Downloads/trinex/docs/PHASE_2C_INTEGRATION.md), and [`docs/MODEL_CARD.md`](file:///C:/Users/User/Downloads/trinex/docs/MODEL_CARD.md).

---

## 📌 Phase 1 Milestones Completed

- [x] Workspace and Git repository inspected (`origin/main` verified).
- [x] Development tools validated (Python 3.13, Node 22, npm 10, Git 2.47).
- [x] Modular directory structure initialized for future ML, DB, and agent components.
- [x] Comprehensive multi-tier `.gitignore` created.
- [x] Python virtual environment created and backend packages installed.
- [x] FastAPI backend configured with CORS and health-check endpoint (`/api/v1/health`).
- [x] React frontend initialized with Vite and Tailwind CSS v4.
- [x] Live backend connection indicator implemented in `App.jsx`.
- [x] Automated test suite (`pytest`) created and verified (3/3 passing).
- [x] Mobile responsive optimizations verified across 320px, 375px, 390px, 768px, 1440px.
- [x] Zero Git commits or pushes made without team approval.

---

## 📌 Phase 2A Milestones Completed

- [x] Machine learning environment initialized with `pandas`, `numpy`, `scikit-learn`, `matplotlib`, `joblib`, `tldextract`, `ucimlrepo`, `pyarrow`.
- [x] Dedicated `machine_learning/` structure created (`data/raw`, `data/processed`, `analysis/figures`, `scripts`, `src`).
- [x] Reproducible dataset downloader created (`download_dataset.py`).
- [x] Verified exact dataset properties: 235,795 samples, 134,850 legitimate, 100,945 phishing.
- [x] Comprehensive inspection performed: 0 missing values, 425 duplicates, 0 conflicting labels.
- [x] Publication-quality figures generated: class distribution, URL length distributions, lexical feature comparisons.
- [x] Reusable offline `URLFeatureExtractor` module created extracting 18 purely lexical and structural numeric features.
- [x] Zero network requests guaranteed during URL feature extraction (verified by unit test sandbox).
- [x] Excluded all 54 post-visit HTML/JS and external reputation features to eliminate data leakage.
- [x] Processed dataset saved locally as Parquet (9.37 MB) and compressed CSV (5.29 MB) with 175,509 registered domain group identifiers for GroupKFold splitting.
- [x] Automated test suite expanded to 22 tests (19 feature extraction tests + 3 health check tests) passing 100%.
- [x] Updated `.gitignore` to prevent raw phishing datasets and large processed files from being tracked in Git.
- [x] Zero Git commits or pushes made without approval.

---

## 📌 Phase 2B Milestones Completed

- [x] Reviewed Phase 2A artifacts, verified label semantics (Phishing as Positive Class), and confirmed zero data leakage.
- [x] Implemented group-based splitting (`GroupShuffleSplit` on 175,509 domain groups) ensuring 100% zero domain overlap between train (70%), validation (15%), and test (15%) splits.
- [x] Trained baseline and candidate models: Dummy Classifier, Logistic Regression (StandardScaler pipeline), and Random Forest Classifier.
- [x] Comprehensive model evaluation conducted across Accuracy, Precision, Recall, F1, Specificity, FPR, FNR, ROC-AUC, PR-AUC, and latency.
- [x] Generated 7 publication-quality evaluation charts and metrics tables in `machine_learning/reports/`.
- [x] Conducted probability calibration and empirical threshold sweep, establishing 3 risk tiers (`LOW`, `SUSPICIOUS`, `HIGH`).
- [x] Selected Random Forest as the optimal model (99.62% validation accuracy, 99.33% recall, 99.86% precision).
- [x] Evaluated selected model on held-out test split: **99.57% Accuracy**, **99.68% Precision**, **99.17% Recall**, **0.19% FPR**.
- [x] Serialized production model artifact to `machine_learning/artifacts/phishing_model.joblib` (2.27 MB) and generated `model_metadata.json`.
- [x] Implemented local prediction module and interactive CLI demo (`machine_learning/src/predictor.py`).
- [x] Evaluated 15+ synthetic Sri Lankan government impersonation scenarios with full report.
- [x] Expanded automated test suite to 31 tests (9 model prediction tests + 19 feature extraction tests + 3 health check tests) passing 100%.
- [x] Authored official AI Model Card (`docs/MODEL_CARD.md`) and technical report (`docs/PHASE_2B_MODEL_TRAINING.md`).
- [x] Zero Git commits or pushes made without approval.

---

## 📌 Phase 2C Milestones Completed

- [x] Reviewed Phase 2B model artifacts, verified label mapping and threshold calibration.
- [x] Implemented modular backend phishing prediction service (`backend/app/services/phishing_service.py`) with singleton pattern and startup pre-warming.
- [x] Created strict Pydantic V2 request & response schemas (`backend/app/schemas/scan.py`) validating syntax, rejecting control characters, and supporting HTTP/HTTPS and schemeless normalization.
- [x] Implemented FastAPI scan endpoint (`POST /api/v1/scan-url`) with OpenAPI Swagger documentation and sanitized error handling.
- [x] Implemented separate model readiness probe (`GET /api/v1/scan-url/readiness`) returning HTTP 503 if the ML model is unavailable.
- [x] Built frontend API service client (`frontend/src/services/api.js`) with configurable `VITE_API_BASE_URL` and safe `.env.example`.
- [x] Created interactive React URL scanner component suite (`URLScanner`, `RiskResult`, `RiskMeter`, `RiskIndicatorList`, `SafetyGuidance`, `ModelInfoBadge`).
- [x] Strictly enforced zero clickable links: submitted URLs and hostnames are rendered exclusively as plain text / code blocks.
- [x] Implemented accessible risk indicators using colors (Emerald/Amber/Rose), distinct icons, and explicit text labels.
- [x] Enforced official verification boundary: returned `verification_status: "not_checked"` and documented separation between ML risk estimation and official `.gov.lk` registry checks.
- [x] Expanded automated test suite to **51 automated tests** (20 API scan tests + 9 model tests + 19 feature extraction tests + 3 health tests) passing 100%.
- [x] Verified frontend production build with Vite (`npm run build` completed in 691ms with 0 errors).
- [x] Authored comprehensive technical report (`docs/PHASE_2C_INTEGRATION.md`) and updated user documentation.
- [x] Zero Git commits or pushes made without approval.

---

## 📌 Phase 3 Milestones Completed

- [x] Researched and verified authoritative primary sources for GovPay, Sri Lanka Police, ICTA, Sri Lanka CERT, GIC, and DMT.
- [x] Created structured, evidence-backed registry (`backend/app/data/official_services.json`) with verified hostnames, payment methods, hotlines, and 6-month review dates.
- [x] Built Pydantic schema validation and cached singleton service (`backend/app/services/official_registry.py`) detecting duplicates and stale evidence.
- [x] Implemented secure hostname verification service (`backend/app/services/service_verification.py`) defeating subdomain spoofing (`gov.lk.attacker.example`), userinfo deception, and lookalikes.
- [x] Implemented statutory procedure verification detecting fraudulent payment methods (e.g. cryptocurrency or personal account transfers for traffic fines).
- [x] Built deterministic combined assessment engine (`backend/app/services/assessment_service.py`) synthesizing ML risk and official evidence across Cases A through F without overriding ML scores.
- [x] Extended FastAPI endpoint (`POST /api/v1/scan-url`) with optional claims and added registry routes (`/api/v1/registry/services`, `/api/v1/registry/status`).
- [x] Created React frontend components (`ServiceClaimSelector`, `OfficialVerificationCard`, `EvidenceSourceList`, `CombinedAssessmentCard`) and updated `URLScanner` and `App.jsx`.
- [x] Strictly enforced zero clickable links for evaluated URLs; allowed clickable links strictly for verified HTTPS government evidence sources.
- [x] Expanded automated test suite to **76 automated tests** (23 registry tests + 20 API scan tests + 9 model tests + 19 feature extraction tests + 3 health tests) passing 100%.
- [x] Evaluated 20 realistic Sri Lankan scenarios (`evaluate_registry_scenarios.py`) in a controlled diagnostic evaluation achieving **100% Hostname Accuracy**, **100% Claim Accuracy**, **100% Procedure Conflict Detection**, **0.0% False Official Verification**, and **246ms response latency** (documented with clear controlled diagnostic evaluation scope).
- [x] Authored comprehensive documentation: `docs/PHASE_3_OFFICIAL_VERIFICATION.md`, `docs/OFFICIAL_REGISTRY_SOURCES.md`, `docs/REGISTRY_MAINTENANCE.md`.
- [x] Zero Git commits or pushes made without approval.

---

## 📌 Phase 4 Milestones Completed

- [x] Implemented deterministic citizen exposure questionnaire collecting structured exposure categories with strict zero-secret validation (`backend/app/schemas/recovery.py`).
- [x] Created 12 evidence-backed Sri Lankan recovery playbooks (`backend/app/data/recovery_playbooks.json`) citing Sri Lanka CERT (101), CBSL, Sri Lanka Police CID Cyber Crime Division (+94 11 232 4663 / +94 11 233 7432), LankaPay (CEFTS), and GIC (1919), distinguishing emergency 119 life-safety calls from cybercrime reporting.
- [x] Implemented deterministic exposure risk & urgency assessor (`backend/app/agent/exposure_assessor.py`) with non-downgrading compromise precedence guarantee.
- [x] Built agent finite state machine (`backend/app/agent/state.py`) tracking 9 valid states and maintaining structured decision audit traces.
- [x] Created topological recovery planner (`backend/app/agent/planner.py`) with dependency resolution, urgency sorting, immediate financial containment prioritization, and commercial bank customization.
- [x] Implemented dynamic replanning engine (`backend/app/agent/replanner.py`) adapting to blocked hotlines, newly remembered OTPs, and unauthorized financial losses while preserving completed tasks and enforcing optimistic concurrency locking.
- [x] Registered 10 modular local tools (`backend/app/agent/tool_registry.py`) operating within a strict 100% offline boundary (0 outgoing network calls).
- [x] Created thread-safe, in-memory recovery session service (`backend/app/services/recovery_session_service.py`) with 60-minute TTL and 500-session capacity cap.
- [x] Built FastAPI recovery endpoints (`POST /api/v1/recovery/sessions`, `GET /sessions/{id}`, `POST /sessions/{id}/assessment`, `POST /sessions/{id}/feedback`, `DELETE /sessions/{id}`, `GET /status`).
- [x] Built comprehensive React 19 recovery wizard (`frontend/src/components/recovery/*`) with intake, adaptive questionnaire, severity card, actionable tasks, structured feedback dialog, replan notification, and decision timeline drawer.
- [x] Integrated scanner handoff button in `RiskResult.jsx` and added dual-tab navigation (URL Scanner vs Recovery Engine) in `App.jsx`.
- [x] Expanded automated test suite to **125 automated tests** (49 Phase 4 tests + 76 baseline tests) passing 100%.
- [x] Implemented and executed 30-scenario Agentic AI Benchmark (`backend/tests/evaluate_agent_scenarios.py`) across controlled synthetic scenarios achieving **100% Severity Accuracy**, **100% Urgency Accuracy**, **86.7% Sri Lanka CERT Appropriate Routing**, **86.7% Sri Lanka Police Cyber Division Appropriate Routing**, and **Bank Customization: 29/29 (100.0% applicable) | 29/30 (96.67% overall)**.
- [x] Implemented and executed 20-scenario Dynamic Replanning Benchmark (`backend/tests/evaluate_replanning_scenarios.py`) achieving **100.0% Pass Rate (20/20)**, verifying stale state version concurrency rejection (HTTP 409), invalid task IDs (HTTP 404), evidence freshness, alternative actions, and loop prevention.
- [x] Executed 3-Way Comparative Paradigm Benchmark (`backend/tests/evaluate_baseline_comparison.py`) comparing ML-only, static checklist, and agentic AI recovery.
- [x] Authored complete technical documentation suite:
  - `docs/PHASE_4_AGENTIC_AI_ENGINE.md`
  - `docs/AGENT_ARCHITECTURE.md`
  - `docs/RECOVERY_PLAYBOOK_SOURCES.md`
  - `docs/AGENT_EVALUATION.md`
  - `docs/RESPONSIBLE_AI_AND_SAFETY.md`
- [x] Verified frontend production build with Vite (`npm run build` completed in ~500ms with 0 errors).
- [x] Verified zero unapproved Git commits or pushes made.
