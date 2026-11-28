# GovLink Rescue AI – Official Registry Maintenance Guide

**Team:** TriNex | InnovaX 1.0 Agentic AI Competition  
**Document Purpose:** Operational Maintenance, Evidence Auditing & Service Addition Workflow  
**Audience:** System Maintainers, Cybersecurity Analysts & Open-Source Contributors  

---

## 1. Evidence Verification Workflow

To preserve the integrity of the official registry and prevent false confirmations, all contributors must follow this multi-step verification pipeline before submitting changes to `backend/app/data/official_services.json`:

```mermaid
flowchart TD
    Identify["1. Identify Official Service or Procedure"] --> Research["2. Research Primary Government Sources (Gazettes, CBSL, .gov.lk)"]
    Research --> Extract["3. Extract Exact Hostnames & Approved Paths"]
    Extract --> Verify["4. Verify Contact Channels & Payment Methods"]
    Verify --> Audit["5. Assign Evidence ID, verified_at, and review_due_at (+6 Months)"]
    Audit --> SchemaCheck["6. Validate with Pydantic Schema (pytest backend/tests/)"]
    SchemaCheck --> Land["7. Land Record in official_services.json"]
```

---

## 2. Rules for Adding New Government Services

1. **Bare Hostnames Only:** Never include protocol prefixes (`https://`) or trailing slashes in `verified_hostnames`. All hostnames must be lowercase ASCII (or valid IDNA Punycode).
2. **Every Subdomain Must Be Explicitly Listed:**
   - Listing `govpay.lk` does **not** automatically verify `pilot.govpay.lk`.
   - If a subdomain is an official service host, add it explicitly to `verified_hostnames`.
3. **Primary HTTPS Evidence Required:**
   - Every service record must have at least one valid evidence citation in the `evidence` array.
   - All `source_url` fields must start with `https://`.
4. **Mandatory Separation of Payment vs. Information:**
   - If an agency's portal is purely informational (such as GIC 1919 or Sri Lanka CERT), set `supported_payment_methods: ["not_applicable"]`.
   - List known scam payment mechanisms (e.g. `cryptocurrency`, `personal_bank_transfer`, `gift_cards`) in `unsupported_fraudulent_methods`.
5. **No Duplicate Service Identifiers:** `service_id` must be globally unique across all entries.

---

## 3. Reviewing Stale Evidence & Freshness Audits

The registry loader dynamically compares the `review_due_at` date of each evidence citation against the current UTC date:
- **Audit Cycle:** Evidence records must be re-verified at least once every **6 months** (180 days).
- **Stale Evidence Behavior:** If `review_due_at < current_date`:
  - The loader marks the service record's status as `stale`.
  - The hostname verification engine reports `stale_evidence`.
  - The combined assessment engine triggers **Case F** (`verification_incomplete`), advising the citizen to independently verify the service via official hotlines (1919) rather than relying on stale registry data.
- **Auditing Procedure:**
  1. Inspect the source URL to ensure the service, hostname, and payment guidelines remain active.
  2. If the procedure has changed, update `official_procedure` and `supported_payment_methods`.
  3. Update `verified_at` to the current date and set `review_due_at` to +6 months.
  4. Increment `registry_version` in the metadata section.

---

## 4. Handling Conflicting Official Evidence

In government transitions, pilot rollouts, or departmental reorganizations, contradictory information may exist:
1. **Statutory Hierarchy:**
   - Acts of Parliament and Extraordinary Gazettes supersede ministerial press releases.
   - Central Bank circulars supersede commercial marketing announcements for payment switches.
2. **Resolution Protocol:**
   - If an official payment method cannot be definitively confirmed from primary sources, mark the evidence as `"verification_status": "pending_verification"`.
   - Services with pending verification are excluded from `verified_procedure` matches and default to `insufficient_evidence`.
   - Document conflicting claims in the `limitations` field to warn citizens of administrative ambiguities.

---

## 5. Developer Test Reproduction

Developers can test registry loading, anti-spoofing defense, and scenario evaluations using the automated test suite:

### 1. Run Complete Pytest Suite:
```powershell
cd C:\Users\User\Downloads\trinex
.\backend\venv\Scripts\python.exe -m pytest backend/tests/ -v
```

### 2. Run 20-Scenario Benchmark Script:
```powershell
$env:PYTHONPATH="backend"
.\backend\venv\Scripts\python.exe backend/tests/evaluate_registry_scenarios.py
```
This script evaluates 20 realistic Sri Lankan scenarios across verified portals, spoofed links, lookalikes, and procedure claims, reporting accuracy and latency metrics to `backend/data/registry_scenario_report.json`.
