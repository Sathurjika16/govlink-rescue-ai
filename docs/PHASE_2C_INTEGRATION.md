# GovLink Rescue AI – Phase 2C Technical Integration Report

**Team:** TriNex  
**Project:** GovLink Rescue AI  
**Competition:** InnovaX 1.0 – Agentic AI Competition  
**Current Milestone:** Phase 2C – FastAPI Integration & React URL Scanner  
**Status:** Completed & Verified  

---

## 1. Executive Summary

In Phase 2C, the machine learning phishing detection model trained and evaluated during Phase 2B (Random Forest with 150 trees, 99.57% test accuracy, 99.68% precision) was integrated with the FastAPI backend and connected to an interactive, accessible React 19 frontend URL scanner.

Citizens can now submit suspicious URLs received via SMS, WhatsApp, email, or messaging platforms to receive immediate, 100% offline risk assessments with clear visual risk meters, observed lexical indicators, and actionable safety advisories.

---

## 2. System Architecture & End-to-End Flow

```mermaid
flowchart TD
    User["Citizen Input in React UI"] -->|"Enters URL & Clicks Scan"| Frontend["URLScanner Component"]
    Frontend -->|"POST /api/v1/scan-url"| FastAPI["FastAPI Gateway"]
    FastAPI -->|"Pydantic V2 Validation"| Validator["URLScanRequest Validator"]
    Validator -->|"Validated & Normalized URL"| PhishingService["PhishingPredictionService (Singleton)"]
    PhishingService -->|"Offline Feature Extraction"| Extractor["URLFeatureExtractor (18 Lexical Features)"]
    Extractor -->|"Feature Vector"| Model["Random Forest Pipeline (phishing_model.joblib)"]
    Model -->|"p = P(Phishing)"| PhishingService
    PhishingService -->|"Map to Risk Tier"| FastAPI
    FastAPI -->|"JSON Response"| Frontend
    Frontend -->|"Render Gauge & Badges"| RiskResult["RiskResult (Plain Text, Non-Clickable)"]
```

---

## 3. Backend Integration Architecture

### 3.1 Model Lifecycle Management
- **Location:** `backend/app/services/phishing_service.py`
- **Singleton Pattern:** The serialized Random Forest artifact (`machine_learning/artifacts/phishing_model.joblib`, 2.27 MB) is loaded into RAM once when the FastAPI server initializes via the application `lifespan` manager in `backend/app/main.py`.
- **Elimination of Cold-Start Overhead:** By keeping the model resident in RAM, per-request inference latency is reduced to $< 1$ millisecond per sample.
- **Independent Readiness Probe:** A dedicated endpoint `GET /api/v1/scan-url/readiness` exposes model readiness separately from general API health. If the model artifact is missing or corrupted, the endpoint returns `HTTP 503 Service Unavailable` with a descriptive message rather than crashing the server.

### 3.2 Privacy & Security Guarantees
- **100% Offline Execution:** URL inspection is strictly pre-visit. The server never initiates DNS lookups, HTTP requests, or socket connections to the target host.
- **Sanitized Logging:** Only the parsed hostname and risk tier are logged. User authentication tokens, session identifiers, and sensitive query parameters are never written to log files.
- **Sanitized Error Responses:** Custom exception handlers intercept Pydantic validation errors (`RequestValidationError`) to strip the raw `"input"` field, ensuring sensitive URLs are never reflected back in error payloads.
- **No Clickable Links:** The frontend renders evaluated hostnames strictly inside monospace `<code>` blocks and never as clickable `<a>` hyperlinks or redirect triggers.

---

## 4. API Specification & Live Examples

### 4.1 URL Scan Endpoint
- **Method & Route:** `POST /api/v1/scan-url`
- **Request Headers:** `Content-Type: application/json`
- **Request Schema:**
  ```json
  {
    "url": "http://govpay-trafficfines-online.com/pay"
  }
  ```
- **Live Output (Fictional Sri Lankan Scam Scenario):**
  ```json
  {
    "hostname": "govpay-trafficfines-online.com",
    "phishing_probability": 1.0,
    "risk_level": "high",
    "prediction": "phishing",
    "model_name": "GovLink Rescue AI - Phishing URL Detector",
    "model_version": "1.0.0",
    "risk_indicators": [
      "Contains 3 high-risk impersonation keyword(s).",
      "Insecure plain HTTP connection."
    ],
    "verification_status": "not_checked",
    "disclaimer": "This is an ML-based risk estimate, not a guarantee of website safety."
  }
  ```

### 4.2 Official Government Portal Example
- **Request:** `{"url": "https://www.gov.lk"}`
- **Live Output:**
  ```json
  {
    "hostname": "www.gov.lk",
    "phishing_probability": 0.0888,
    "risk_level": "low",
    "prediction": "legitimate",
    "model_name": "GovLink Rescue AI - Phishing URL Detector",
    "model_version": "1.0.0",
    "risk_indicators": [],
    "verification_status": "not_checked",
    "disclaimer": "This is an ML-based risk estimate, not a guarantee of website safety."
  }
  ```

### 4.3 Schemeless URL Handling
- **Request:** `{"url": "govpay.lk.fine-portal.xyz/verify?user=7482"}`
- **Behavior:** The validator recognizes the absence of an explicit scheme and normalizes the input to `http://govpay.lk.fine-portal.xyz/verify?user=7482`, matching the training pipeline's feature extractor.
- **Live Output:**
  ```json
  {
    "hostname": "govpay.lk.fine-portal.xyz",
    "phishing_probability": 1.0,
    "risk_level": "high",
    "prediction": "phishing",
    "model_name": "GovLink Rescue AI - Phishing URL Detector",
    "model_version": "1.0.0",
    "risk_indicators": [
      "Contains 4 high-risk impersonation keyword(s).",
      "Insecure plain HTTP connection."
    ],
    "verification_status": "not_checked",
    "disclaimer": "This is an ML-based risk estimate, not a guarantee of website safety."
  }
  ```

---

## 5. React URL Scanner Frontend Architecture

### 5.1 Component Structure
```text
frontend/src/
├── components/
│   ├── URLScanner.jsx         # Primary card: input field, validation, quick samples, submit
│   ├── RiskResult.jsx         # Result presentation: hostname, meter, guidance, reset
│   ├── RiskMeter.jsx          # Visual gauge: percentage, color bar, legend
│   ├── RiskIndicatorList.jsx  # List of observed lexical indicators + explainability note
│   ├── SafetyGuidance.jsx     # Actionable guidance tailored to Low, Suspicious, or High
│   └── ModelInfoBadge.jsx     # Model version transparency & verification boundary
├── services/
│   └── api.js                 # Centralized fetch API client with timeout & error handling
├── App.jsx                    # Root application container with system status card
└── .env.example               # Documents VITE_API_BASE_URL
```

### 5.2 Accessibility & Mobile Design
- **Colorblind-Safe Design:** Uses color (Emerald, Amber, Rose), prominent text badges, and SVG icons simultaneously so no information is conveyed by color alone.
- **Mobile Touch Targets:** All interactive buttons (`Scan URL`, `Scan Another URL`, `Re-check Status`, sample scenario pills) maintain minimum touch targets of $\ge 44\text{px}$ across all breakpoints.
- **Responsive Breakpoint Verification:**
  - `320px` (Ultra-compact mobile): Clean stacked layout, no horizontal scrollbar.
  - `375px` & `390px` (Modern mobile phones): Compact header, full-width touch buttons.
  - `768px` (Tablets): 2-column status grids, side-by-side button alignments.
  - `1440px` (Desktop displays): 4-column status grid, max-width 7xl container.

---

## 6. Official Service Verification Boundary (Phase 2C Limitation)

In Phase 2C:
- The `verification_status` field returns strictly `"not_checked"`.
- **Why this separation is essential:** A pure machine learning model evaluates statistical and lexical patterns (e.g. keywords, length, dots). Legitimate government websites with non-standard ports (such as `https://www.treasury.gov.lk:8443`) or repeated path segments can trigger elevated ML scores because attackers frequently abuse ports. Conversely, attackers can host phishing forms on compromised `.gov.lk` subdomains or cloud services.
- **Phase 3 Solution:** Phase 3 will introduce the authoritative `.gov.lk` service registry to verify official agency portals independently of ML anomaly scoring.

---

## 7. Automated Test Suite Results

All **51 automated test cases** are passing:
```text
============================= test session starts =============================
platform win32 -- Python 3.13.0, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\User\Downloads\trinex

backend/tests/test_feature_extraction.py .................. [19 tests PASSED]
backend/tests/test_health.py             ...                [ 3 tests PASSED]
backend/tests/test_model_prediction.py   .........          [ 9 tests PASSED]
backend/tests/test_scan_api.py           .................... [20 tests PASSED]
======================== 51 passed, 1 warning in 8.39s ========================
```

### Test Coverage Highlights:
1. Valid HTTP and HTTPS URL scanning.
2. Schemeless URL normalization and parsing.
3. Unsupported scheme rejection (`ftp://`, `javascript:`, `data:`, `file:`, `mailto:` $\to 422$).
4. Control character and oversized input rejection ($> 2048$ chars $\to 422$).
5. Sanitized validation error responses (zero credential/query parameter leakage).
6. Punycode / IDN lookalike hostname detection.
7. Deterministic mock threshold boundary validation (Low $< 0.25$, Suspicious $0.25 - 0.70$, High $\ge 0.70$).
8. Model singleton caching across consecutive requests.
9. Model readiness probe (`GET /api/v1/scan-url/readiness`).
10. Model failure simulation (`HTTP 503 Service Unavailable`).
11. Strict socket-level network call blocking (zero network requests guarantee).
12. Health check and root route regression verification.

---

## 8. Frontend Production Build Verification

```text
> cd frontend
> npm run build

vite v8.4.0 building client environment for production...
transforming...
✓ 23 modules transformed.
rendering chunks...
computing gzip size...
dist/index.html                   0.50 kB │ gzip:  0.32 kB
dist/assets/index-BFFtJzUU.css   45.66 kB │ gzip:  7.94 kB
dist/assets/index-CLbesSrk.js   256.77 kB │ gzip: 77.35 kB

✓ built in 691ms
```
Zero build errors. Bundle is optimized and production-ready.

---

## 9. Execution Commands

### Run FastAPI Backend:
```powershell
cd C:\Users\User\Downloads\trinex
.\backend\venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --reload --port 8000
```
Swagger API Documentation: `http://127.0.0.1:8000/docs`

### Run React Frontend:
```powershell
cd C:\Users\User\Downloads\trinex\frontend
npm run dev
```
Frontend Web Application: `http://localhost:5173`

### Run Automated Backend Tests:
```powershell
cd C:\Users\User\Downloads\trinex
.\backend\venv\Scripts\python.exe -m pytest backend/tests/ -v
```

---

## 10. Manual Testing Instructions

1. Start both the backend and frontend using the commands above.
2. Open `http://localhost:5173` in a web browser.
3. Verify that the **System Status Card** reports:
   - API Status: `Healthy (200 OK)`
   - ML Model Readiness: `RandomForest (v1.0.0) Ready`
4. Test **High Risk Scenario**: Click the sample button `Fake GovPay Fine (High Risk)` or paste `http://govpay-trafficfines-online.com/pay`. Click **Scan URL Risk**. Verify that:
   - Phishing probability displays `100.0%`.
   - Risk assessment badge is `High Risk` (Rose).
   - Observed characteristics list keyword presence and plain HTTP.
   - Immediate safety advisory cautions against entering NIC numbers or payment card details.
   - Target hostname is displayed as non-clickable plain text.
5. Click **Scan Another URL** to reset the input field.
6. Test **Low Risk Scenario**: Click `Official Gov Portal (Low Risk)` (`https://www.gov.lk`). Verify that:
   - Phishing probability displays `8.9%`.
   - Risk assessment badge is `Low Risk` (Emerald).
   - Safety advisory reminds citizens that low risk does not guarantee website safety.
7. Test **Validation Rejection**: Enter `ftp://example.com/file` or `javascript:alert(1)`. Verify that an unprocessable entity error message is displayed cleanly without echoing sensitive parameters.
