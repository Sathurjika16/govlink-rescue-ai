# GovLink Rescue AI – Responsible AI, Safety & Privacy Framework

**Team:** TriNex | InnovaX Agentic AI Competition  
**Document:** Governance, Safety Guarantees & Privacy Enforcement  
**Status:** Implemented & Verified across Backend, Agent, and Frontend  

---

## 1. Safety & Privacy Mandate

In incident recovery systems, citizens seeking help are often distressed, confused, and vulnerable to secondary victimization. If an AI system requests or inadvertently collects passwords, card numbers, or OTP codes, it creates an extreme security hazard.

GovLink Rescue AI is built upon **Privacy-by-Design** and **Deterministic Safety Principles**:
1. **Zero Secret Collection:** The system never asks for, accepts, or stores passwords, PINs, OTP codes, card CVVs, or full 16-digit card numbers.
2. **Strict Offline Execution:** The entire inference and recovery pipeline runs 100% locally with zero external network socket calls.
3. **No Autonomous Financial Execution:** The agent provides advisory guidance and click-to-dial shortcuts; it never autonomously interfaces with commercial bank APIs.
4. **Deterministic Compromise Precedence:** The agent guarantees that reported human exposure always overrides heuristic ML or domain verification scores.

---

## 2. Zero-Credential Privacy Enforcement

### 2.1 Structured Category Intake
The citizen recovery questionnaire (`backend/app/schemas/recovery.py` and `frontend/src/components/recovery/ExposureQuestionnaire.jsx`) uses **structured binary checkboxes and enum categories** rather than free-form credential entry:
- `entered_card_details` (Yes/No)
- `shared_otp_code` (Yes/No)
- `entered_banking_credentials` (Yes/No)
- `downloaded_app` (Yes/No)

### 2.2 Rejection of Sensitive Number Patterns
If a citizen accidentally pastes sensitive financial numbers into optional notes or feedback fields, `validate_no_sensitive_values` automatically intercepts the request and raises an HTTP 422 Unprocessable Entity error:

```python
# Check for card number pattern (13-19 consecutive or spaced/hyphenated digits)
if re.search(r"\b\d{13,19}\b", text) or re.search(r"\b(?:\d[ -]?){13,19}\b", text):
    raise ValueError("Privacy rejection: Content appears to contain a credit or debit card number.")

# Check for OTP or PIN pattern
if re.search(r"\b(?:otp|one[- ]time[- ]password|pin|code)\b.{0,15}?\b\d{4,8}\b", text, re.IGNORECASE):
    raise ValueError("Privacy rejection: Content appears to contain an OTP or PIN code.")
```

### 2.3 Non-Reflective Error Responses
To prevent credential logging, error responses from the FastAPI validator **never echo back** the submitted card number or OTP in the HTTP response body or application log files.

---

## 3. Strict 100% Offline Operational Boundary

GovLink Rescue AI executes in a sandboxed, zero-egress environment:
- **No Paid Cloud LLMs:** The agentic reasoning is driven by deterministic finite state machines, rule graphs, and topological dependency resolvers.
- **No External Sockets:** Model inference (Random Forest), hostname normalization, registry lookups, and playbook queries are executed entirely in local memory.
- **Automated Socket Mock Verification:** Automated unit test `test_zero_network_calls_during_recovery_planning` in `backend/tests/test_agent_safety.py` mocks all Python socket and HTTP endpoints, asserting zero outgoing packets are emitted during a full recovery session.

---

## 4. Compromise Precedence & Non-Downgrading Guarantee

A critical vulnerability in naive security tools is the **False Sense of Security**:
> *Scenario:* An attacker uses a legitimate government domain with an open redirect or compromised page. The ML model predicts 0.05 (Low Risk) and the registry verifies the hostname. The citizen, however, entered their debit card and gave an OTP to a scammer on that page.

### The GovLink Precedence Rule:
If human exposure is reported, **the system strictly elevates severity to `CRITICAL` and urgency to `IMMEDIATE`**, regardless of the URL score. The system appends an explicit rule audit notice:
```text
NOTE: Even though the evaluated URL had a low machine-learning risk score or matched a registry hostname, 
the severity remains high/critical because sensitive credentials or authentication codes were reportedly shared.
```

---

## 5. In-Memory Ephemeral Sessions & Storage Hygiene

To protect citizens on shared family devices or public internet cafes:
1. **60-Minute TTL:** All recovery sessions in `backend/app/services/recovery_session_service.py` expire and are permanently purged after 60 minutes of inactivity.
2. **Zero Browser LocalStorage:** Session IDs and assessment state are held strictly in **React component memory**. Closing or refreshing the browser tab immediately purges all session traces.
3. **Capacity Hard Cap:** The session service enforces a hard limit of 500 concurrent in-memory sessions, automatically pruning the oldest inactive sessions to prevent denial-of-service memory exhaustion.

---

## 6. Regulatory & Legal Disclaimers

Every API response and frontend view explicitly presents the system's operational boundaries:
- **Advisory Guidance:** GovLink Rescue AI provides defensive advisory guidance based on citizen-reported categories.
- **No Guarantee of Fund Recovery:** Recovery of stolen funds is subject to commercial bank fraud policies, LankaPay interbank clearing rules, and Sri Lanka Police legal processes.
- **Emergency Law Enforcement:** Citizens in active physical danger or facing severe financial extortion are instructed to immediately dial Sri Lanka Police at **119** or proceed to their nearest police station.
