# GovLink Rescue AI – Agent Evaluation & Comparative Benchmark

**Team:** TriNex (3 Members)  
**Project:** GovLink Rescue AI | InnovaX 1.0 Agentic AI Competition  
**Evaluation Suite:** 30 Sri Lankan Citizen Exposure Scenarios (`backend/tests/evaluate_agent_scenarios.py`)  
**Data Artifact:** `backend/data/agent_scenario_report.json`  
**Status:** 100% Passed (30/30)  

---

## 1. Evaluation Methodology & Controlled Diagnostic Scope

Evaluating an agentic incident recovery system requires measuring performance beyond simple classification accuracy. While Phase 2B evaluated ML model accuracy on phishing URLs (99.57%), Phase 4 evaluates the **agentic reasoning, state management, contextual adaptation, and dynamic replanning** of the recovery engine.

### Evaluation Criteria:
1. **Exposure Severity Alignment:** Does the agent evaluate the correct severity tier (`CRITICAL`, `HIGH`, `MODERATE`, `LOW`, `NONE_REPORTED`, `UNKNOWN`) based on citizen actions?
2. **Recovery Urgency Alignment:** Does the agent assign the appropriate time sensitivity (`IMMEDIATE` within minutes, `URGENT` within hours, `ROUTINE` monitoring)?
3. **Institutional Routing Coverage:** Are citizens connected to official Sri Lankan response channels (Sri Lanka CERT 101, Police CID Cyber Crime +94 11 232 4663 / +94 11 233 7432, Bank Card Centers, distinguishing 119 for immediate life-safety emergencies)?
4. **Action Prioritization:** Is the most urgent containment action placed at Priority 1 (e.g. freezing an exposed card before filing a CERT report)?
5. **Dynamic Replanning Responsiveness:** Does the agent successfully adapt when a citizen reports a blocked task or escalates their incident?
6. **Execution Latency:** Does the engine operate with sub-second responsiveness without requiring cloud LLM round trips?

---

## 2. Quantitative Benchmark Results

The 30-scenario benchmark was executed against the local FastAPI test client:

```powershell
.\backend\venv\Scripts\python.exe backend/tests/evaluate_agent_scenarios.py
```

### Aggregate Performance Summary:

| Performance Metric | Measured Result | Benchmark Target | Verdict |
| :--- | :--- | :--- | :--- |
| **Total Controlled Synthetic Scenarios** | **30** | 30 | Complete |
| **Severity Assessment Accuracy** | **100.0% (30/30)** | $\ge 95.0\%$ | **Exceeded** (Measured Accuracy) |
| **Urgency Assessment Accuracy** | **100.0% (30/30)** | $\ge 95.0\%$ | **Exceeded** (Measured Accuracy) |
| **Sri Lanka CERT (101) Appropriate Routing** | **86.7% (26/30)** | $\ge 80.0\%$ | **Targeted Correct** (Omitted only for routine/safe queries) |
| **Sri Lanka Police Cyber Appropriate Routing**| **86.7% (26/30)** | $\ge 80.0\%$ | **Targeted Correct** (CID Cyber Crime Division / Station CIB) |
| **Commercial Bank Customization** | **29/29 (100.0% applicable) / 29/30 (96.67% all)**| $100.0\%$ | **Verified** |
| **Dynamic Replanning Success** | **100.0% (20/20 benchmark)** | $100.0\%$ | **Verified Across All Scenarios** |
| **Mean Response Latency** | **~80 ms** | $< 500\text{ ms}$ | **Real-Time Deterministic** |

---

## 3. Comparative Paradigm Benchmark

To demonstrate why an agentic recovery architecture is necessary, the system was evaluated against two traditional industry baselines across 30 controlled synthetic scenarios:

- **Baseline A (Machine Learning Phishing Detector):** Standard lexical URL classifier that outputs a probability score (e.g., Phase 2 alone).
- **Baseline B (Static Cybersecurity Checklist):** Generic 6-point post-compromise advice modeled on public Sri Lankan CERT and CBSL advisories.
- **Proposed Agentic System (GovLink Rescue AI):** Closed-loop perceive-decide-plan-observe-replan engine with evidence-backed Sri Lankan playbooks.

### Comprehensive Comparison Matrix:

| Capability Dimension | Baseline A (ML-Only Detector) | Baseline B (Static General List) | Proposed Agentic AI (GovLink Rescue AI) |
| :--- | :--- | :--- | :--- |
| **Pre-Visit Risk Scoring (Feature Availability)**| ✅ Available (26/26, 100.0%) | ❌ N/A (No URL tool) | ✅ **Available (26/26, 100.0%)** |
| **Post-Exposure Awareness (Feature Availability)**| ❌ N/A (Detector only). Stops at URL scoring. | ⚠️ Available (30/30). Same advice for all incidents. | ✅ **Available (30/30, 100.0%). Evaluates structured exposure.** |
| **Exposure Severity Stratification (Measured)** | ❌ N/A (No severity module). | ❌ N/A (Fixed checklist). | ✅ **Measured Accuracy: 30/30 (100.0%).** |
| **Recovery Urgency Stratification (Measured)** | ❌ N/A (No urgency module). | ❌ N/A (All steps identical weight). | ✅ **Measured Accuracy: 30/30 (100.0%).** |
| **Action Appropriateness (Correctness)** | ❌ N/A (No action set). | ⚠️ 25/30 (83.3% appropriate). | ✅ **Appropriate Correctness: 30/30 (100.0%).** |
| **Sri Lankan Agency Routing** | ❌ N/A (No routing). | ⚠️ 30/30 (100.0% blanket frequency). | ✅ **Appropriate Routing: CERT 101 (86.7%), CID Cyber (+94 11 232 4663) (86.7%).** |
| **Bank Name Customization** | ❌ N/A (No bank awareness). | ❌ 0/29 (0.0% Generic "call bank"). | ✅ **29/29 (100.0% applicable) / 29/30 (96.67% overall).** |
| **Closed-Loop Replanning** | ❌ N/A (Static model score). | ❌ N/A (Rigid static text). | ✅ **100% Adaptive (20/20 passed in replanning benchmark).** |
| **Zero-Credential Privacy Guardrail** | ✅ Enforced (URL only). | ✅ Enforced (Static text). | ✅ **Enforced (Strict Pydantic regex schema, zero raw secrets).** |
| **Offline Privacy Boundary** | ✅ Enforced (Local model). | ✅ Enforced (Offline text). | ✅ **Enforced (0 outbound calls, deterministic local runtime).** |
| **Average Response Latency** | ~15 ms | ~0.5 ms | **~80 ms (Ultra-fast, deterministic in-memory execution).** |

---

## 4. Scenario Breakdown Highlights

### Scenario 1 (SCEN-AGENT-01): GovPay Traffic Fine Impersonation (Card + OTP)
- **Exposure:** Citizen clicked link, entered card details, and shared SMS OTP.
- **Assessed Severity / Urgency:** `CRITICAL` / `IMMEDIATE`.
- **Top Task:** `ACT-CRD-01` (Instantly Freeze / Block Card via Official Bank Hotline).
- **Outcome:** **PASS** (6 actionable tasks generated, customized for Commercial Bank, routing to CERT 101 and CID Cyber Crime).

### Scenario 2 (SCEN-AGENT-02): GovPay Traffic Fine (Link Clicked Only, No Data Submitted)
- **Exposure:** Citizen clicked link but stopped before typing any info.
- **Assessed Severity / Urgency:** `LOW` / `ROUTINE`.
- **Top Task:** `ACT-LNK-01` (Close Tab & Clear Browser Cache and Cookies).
- **Outcome:** **PASS** (Prevents unnecessary citizen panic while ensuring browser safety).

### Scenario 27 (SCEN-AGENT-27): Remote Access Support Scam (AnyDesk / TeamViewer)
- **Exposure:** Citizen installed APK and granted remote screen sharing permissions.
- **Assessed Severity / Urgency:** `CRITICAL` / `IMMEDIATE`.
- **Top Task:** `ACT-APP-01` (Immediately Enable Airplane Mode to Cut C2 Connection).
- **Outcome:** **PASS** (Prioritizes immediate physical network severing before password rotation).

### Scenario 30 (SCEN-AGENT-30): Closed-Loop Replanning Under Adversity
- **Phase 1 (Intake):** Citizen entered card details on fake GovPay portal -> Plan v1 generated with `ACT-CRD-01` (Call Bank Hotline).
- **Phase 2 (Obstacle):** Citizen reports hotline phone line is continuously busy (`status: BLOCKED`).
- **Phase 3 (Escalation):** Citizen simultaneously discovers an unauthorized SMS debit alert (`new_financial_loss_reported: True`).
- **Phase 4 (Replanning):** Engine dynamically mutates plan to Plan v2:
  1. Injects `ACT-CRD-ALT-APP` ("Alternative: In-App Temporary Card Lock").
  2. Preserves `ACT-CRD-01` as `BLOCKED` for fraud audit evidence.
  3. Escalates recovery urgency to `IMMEDIATE`.
  4. Injects `ACT-TX-01` (Lodge Formal Dispute), `ACT-TX-02` (LankaPay Recall), and `ACT-TX-03` (Police CID Complaint).
- **Outcome:** **PASS** (Full closed-loop agentic replanning verified).
