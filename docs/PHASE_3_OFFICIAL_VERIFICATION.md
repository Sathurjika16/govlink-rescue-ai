# GovLink Rescue AI – Phase 3 Technical Report: Official Government Service Registry & Evidence-Based Verification

**Team:** TriNex (3 Members)  
**Project:** GovLink Rescue AI  
**Competition:** InnovaX 1.0 – Agentic AI Competition  
**Current Milestone:** Phase 3: Official Government Service Registry & Evidence-Based Verification  
**Status:** Completed & Verified  

---

## 1. Executive Summary

Phase 3 introduces an evidence-based official Sri Lankan government service verification system that operates alongside the machine learning phishing detection model established in Phase 2.

The system enforces a strict architectural boundary between four independent dimensions:
1. **Machine Learning Anomaly Estimation:** Statistical phishing probability based on 18 pre-visit URL lexical and structural features.
2. **Official Hostname Verification:** Exact, normalized cross-checking against a versioned, evidence-backed registry of verified Sri Lankan government domains.
3. **Claimed Government Service Verification:** Evaluating whether an explicitly claimed public service matches the official records registered to that domain.
4. **Official Payment Procedure Verification:** Detecting fraudulent payment procedures (e.g. demanding cryptocurrency, gift cards, or personal bank transfers for police traffic fines) directly against statutory Sri Lankan guidelines.

The system prioritizes **GovPay and Sri Lanka Police traffic fine impersonation scams**, providing citizens with transparent, non-technical advisories and clickable citations to primary government evidence.

---

## 2. Multi-Dimensional Verification Architecture

```mermaid
flowchart TD
    Citizen["Citizen Input: URL + Optional Service/Payment Claim"] --> API["FastAPI POST /api/v1/scan-url"]
    
    subgraph Engine1["Engine 1: Statistical Machine Learning"]
        Extractor["URLFeatureExtractor (18 Offline Lexical Features)"] --> Model["Random Forest Pipeline (150 Trees)"]
        Model --> MLScore["Phishing Probability: p in [0.0, 1.0]"]
    end
    
    subgraph Engine2["Engine 2: Evidence-Backed Registry"]
        Normalizer["Secure Hostname Normalizer (Anti-Spoofing)"] --> Registry["Official Registry Service (JSON)"]
        ClaimVerifier["Service & Payment Procedure Verifier"] --> Registry
        Registry --> Evidence["Evidence Citations (Host, Service, Procedure)"]
    end
    
    API --> Engine1
    API --> Engine2
    
    MLScore --> CombinedEngine["Combined Assessment Engine (Deterministic Rules A - F)"]
    Evidence --> CombinedEngine
    
    CombinedEngine --> Response["Unified Citizen Guidance (ML Preserved + Evidence Cited)"]
    Response --> UI["React Frontend (Non-Clickable Target, Trusted Evidence Links)"]
```

---

## 3. Secure Hostname Normalization & Anti-Spoofing Defense

Attackers employ deceptive hostname patterns to bypass naive domain checks. `backend/app/services/service_verification.py` implements multi-layer defenses:

| Deception Attack Vector | Example Malicious Input | Normalization / Defense Mechanism | Verification Output |
| :--- | :--- | :--- | :--- |
| **Subdomain Spoofing** | `http://gov.lk.fine-portal.attacker.example/pay` | Resolves the full canonical host `gov.lk.fine-portal.attacker.example`. Verifies exact match against registry, not substring or suffix. | `unknown_hostname` (Not Verified) |
| **Userinfo Deception** | `http://police.lk@fake-server.example/pay` | Strips embedded credentials (`police.lk@`) and extracts true destination host `fake-server.example`. | `unknown_hostname` (Flagged) |
| **Substring Lookalike** | `http://govpay-trafficfines-online.com/pay` | Rejects keyword substring matches. Does not trust keywords like `govpay` on non-registered domains. | `unknown_hostname` (Not Verified) |
| **Path Keyword Mimicry** | `http://attacker.example/www.govpay.lk` | Evaluates only netloc hostname, ignoring path components. | `unknown_hostname` (Not Verified) |
| **Punycode / IDNA Lookalike** | `http://xn--g0v-ppa.example.com/portal` | Decodes IDNA punycode to ASCII and evaluates against exact ASCII registered hostnames. | `unknown_hostname` (Not Verified) |
| **Explicit Non-Standard Ports** | `https://treasury.gov.lk:8443/customs` | Separates port `8443` from hostname `treasury.gov.lk`. Evaluates hostname independently while tracking the explicit port. | `verified_hostname` (Anomaly Warned) |
| **Case & Trailing Dots** | `HTTPS://WWW.GOVPAY.LK./pay` | Normalizes to lowercase `www.govpay.lk` and strips trailing root dots. | `verified_hostname` (Verified Match) |

---

## 4. Government-Service Claim & Procedure Verification

The scanner optionally accepts citizen-supplied claims:
- `claimed_service`: The public service the message claimed to represent (e.g. `govpay_traffic_fines`, `sl_police_portal`, `dmt_vehicle_services`).
- `claimed_payment_method`: The payment channel requested by the sender.

### Fraudulent Procedure Detection Rules:
- Under the **Motor Traffic Act** and **Police Department Guidelines**, spot fine notices carry a mandatory **14-day statutory grace period**.
- Fines are payable via GovPay / participating commercial banking apps, or physically at Post Office counters islandwide.
- **Sri Lanka Police never demand payment via cryptocurrency, gift cards, WhatsApp links, or direct bank transfers to personal accounts.**
- If a user reports that a message demanded cryptocurrency or a personal bank transfer for a traffic fine, the engine immediately flags a **`procedure_mismatch`**, triggering an urgent citizen advisory regardless of what domain the link uses.

---

## 5. Combined Assessment Engine: Rules A through F

The combined assessment engine (`backend/app/services/assessment_service.py`) synthesizes ML risk and registry evidence using deterministic rules and responsible citizen language:

### Case A: Low ML Risk + Verified Hostname
- **Category:** `verified_portal_low_risk`
- **Verdict Title:** Official Registry Match (Low ML Risk)
- **Explanation:** *"This hostname matches a currently verified registry record. The specific request or transaction has not been independently verified."*
- **Action:** If you initiated this visit, ensure you are using an official service path. If you received this link unexpectedly via SMS, independently confirm with the relevant department before making payments.

### Case B: High ML Risk + Unknown Hostname
- **Category:** `high_risk_unverified`
- **Verdict Title:** High Phishing Risk (Not Found in Official Registry)
- **Explanation:** *"The URL exhibits structural and lexical anomalies consistent with phishing patterns, and this hostname was not found in our current official service registry."*
- **Action:** Do not click this link, submit credentials, or make payments. Verify government notices through official channels such as 1919 or Post Office counters.

### Case C: High or Suspicious ML Risk + Verified Hostname (Preserves ML Integrity!)
- **Category:** `verified_portal_anomaly_warning`
- **Verdict Title:** Official Hostname Match with Anomaly Warning
- **Explanation:** *"This hostname matches a currently verified registry record, but the machine learning model detected unusual URL characteristics (such as a non-standard port or unusual path structure). The machine learning risk score is preserved and has not been overridden."*
- **Action:** Exercise caution. Check the address bar carefully to ensure no unauthorized redirects occur. Verify unexpected payment requests directly with the department's official hotline.

### Case D: Low ML Risk + Unknown Hostname
- **Category:** `unverified_hostname_low_ml`
- **Verdict Title:** Not Found in Official Registry (Low ML Risk)
- **Explanation:** *"The machine learning model detected fewer lexical anomalies, but this hostname was not found in our current official service registry. Absence from this registry does not definitively prove a site is illegitimate, nor does a low ML score guarantee safety."*
- **Action:** Exercise caution. Confirm the organization's authentic web address through the Government Information Centre directory (1919) before entering personal data or financial details.

### Case E: Documented Procedure or Service Conflict
- **Category:** `procedural_conflict`
- **Verdict Title:** Documented Official Procedure Conflict
- **Explanation:** Direct evidence-backed procedural mismatch (e.g. cryptocurrency or personal account transfer demanded for a traffic fine).
- **Action:** Do not proceed with the requested payment. Documented statutory procedures and official guidelines do not authorize payment via cryptocurrency, gift cards, or direct transfers to personal bank accounts.

### Case F: Registry Unavailable or Stale Evidence
- **Category:** `verification_incomplete`
- **Verdict Title:** Official Registry Verification Incomplete
- **Explanation:** *"Official registry verification could not be completed or evidence requires audit. Do not rely on machine learning scores alone to determine legitimacy."*
- **Action:** Independently verify this service through a trusted official channel, such as the Government Information Centre (dial 1919 islandwide).

---

## 6. Automated Testing Suite & 20-Scenario Benchmark

### 6.1 Pytest Suite Results
All **76 automated unit and integration tests** are passing:
```text
============================= test session starts =============================
platform win32 -- Python 3.13.0, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\User\Downloads\trinex

backend/tests/test_feature_extraction.py ...................            [ 25%]
backend/tests/test_health.py             ...                            [ 28%]
backend/tests/test_model_prediction.py   .........                      [ 40%]
backend/tests/test_official_registry.py  .......................        [ 73%]
backend/tests/test_scan_api.py           ....................           [100%]

======================== 76 passed, 1 warning in 8.85s ========================
```

### 6.2 20-Scenario Benchmark Evaluation (`evaluate_registry_scenarios.py`)

> [!IMPORTANT] Controlled Diagnostic Evaluation Scope
> This 20-scenario suite is a **controlled diagnostic evaluation** designed to verify specific edge cases: subdomain spoofing, userinfo deception, port separation, procedure conflicts, and legitimate portal matching. While 20/20 test cases performed as expected (100% logic adherence on this suite), this benchmark does **not** claim 100% real-world accuracy on arbitrary unseen web traffic. Real-world efficacy depends on registry currency, domain registration monitoring, and ongoing threat intelligence updates.

```text
======================================================================
GovLink Rescue AI - 20 Sri Lankan Scenario Evaluation (Phase 3)
======================================================================
Total Scenarios Evaluated:              20
Hostname Matching Accuracy:             100.0% (20/20)
Service Claim Verification Accuracy:    100.0% (20/20)
Procedure Verification Accuracy:        100.0% (20/20)
Combined Verdict Correctness:           100.0% (20/20)
False Official Verification Rate:       0.0% (0/20)
Average Response Latency:               246.35 ms
----------------------------------------------------------------------
CONTROLLED EVALUATION NOTE:
This 20-scenario benchmark is a controlled diagnostic evaluation on curated
test cases to verify anti-spoofing and procedure conflict detection logic.
It does NOT claim 100% real-world accuracy on unseen or future web traffic.
======================================================================
```

---

## 7. Frontend Integration & Evidence Display

- **Service Claim Selector:** Expandable dropdown allows citizens to cross-check claimed services and payment methods.
- **Evidence Source Citations:** Authoritative primary sources are displayed as clickable links **only when they originate from verified registry records** with HTTPS URLs.
- **Non-Clickable Target URLs:** Evaluated suspicious URLs are strictly rendered inside plain-text monospace blocks to prevent accidental citizen clicks.
- **Production Build:** `npm run build` completed in **484ms** with 0 errors.

---

## 8. Responsible AI & Citizen Safety Boundaries

1. **No Absolute Safety Guarantee:** A verified hostname match does not guarantee that a specific payment request or webpage is authentic.
2. **No Blind ML Suppression:** The ML score is never forced to zero because a domain matches the registry. Structural anomalies on legitimate domains are highlighted transparently.
3. **No Network Requests to Target:** All evaluations run 100% offline. The system never connects to, visits, or executes content from user-submitted URLs.
4. **Zero Personal Data Collection:** The platform collects only category selections and URL strings; it never collects passwords, NIC numbers, PINs, or credit card numbers.
