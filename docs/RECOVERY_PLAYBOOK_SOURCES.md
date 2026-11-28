# GovLink Rescue AI – Sri Lankan Recovery Playbooks & Authoritative Sources

**Team:** TriNex | InnovaX Agentic AI Competition  
**Document:** Regulatory Evidence & Playbook Registry (`backend/app/data/recovery_playbooks.json`)  
**Status:** Version 1.1.0 Verified  

---

## 1. Overview & Authoritative Evidence Baseline

GovLink Rescue AI operates strictly on evidence-based cybersecurity guidelines. All 12 recovery playbooks are constructed from authoritative primary sources published by Sri Lankan government agencies, regulatory institutions, and national payment operators. Homepage URLs alone are insufficient evidence; all guidance is linked to exact official operational pages:

1. **Sri Lanka CERT|CC** (National Computer Emergency Readiness Team)
   - Primary Mandate: National cybersecurity incident response, technical takedown coordination.
   - Authoritative Hotline: **101** | General: **+94 11 269 1626** | Incident Email: **report@cert.gov.lk**
   - Exact Source Subpages:
     - Contact & Reporting Channels: [https://www.cert.gov.lk/contact/](https://www.cert.gov.lk/contact/)
     - Incident Submission: [https://www.cert.gov.lk/report-incident/](https://www.cert.gov.lk/report-incident/)

2. **Central Bank of Sri Lanka (CBSL)** (Financial Consumer Protection Department)
   - Primary Mandate: Regulation of commercial banks, customer protection, electronic dispute guidelines.
   - Authoritative Hotline: **1935** | Financial Consumer Protection: **+94 11 247 7966** | Email: **fcpd@cbsl.lk**
   - Exact Source Subpages:
     - Financial Consumer Protection & Disputes: [https://www.cbsl.gov.lk/en/financial-consumer-protection](https://www.cbsl.gov.lk/en/financial-consumer-protection)
     - National Payment Systems: [https://www.cbsl.gov.lk/en/payments/national-payment-system](https://www.cbsl.gov.lk/en/payments/national-payment-system)

3. **Sri Lanka Police – Criminal Investigation Department (CID) Cyber Crime Division**
   - Primary Mandate: Criminal investigation and prosecution of financial fraud, identity theft, and cyber crimes.
   - Cyber Division Direct Phone: **+94 11 232 4663** / **+94 11 233 7432** | Email: **tele.branch@police.lk**
   - Emergency Notice: **119 is strictly for immediate life-safety and physical danger emergencies.** Cyber financial fraud and online scams must be filed through the CID Cyber Crime Division or at the nearest local police station for a certified Crime Information Book (CIB) entry.
   - Exact Source Subpages:
     - Contact Directory: [https://www.police.lk/index.php/contact-us](https://www.police.lk/index.php/contact-us)
     - Crime & Cyber Divisions: [https://www.police.lk/index.php/crime-division](https://www.police.lk/index.php/crime-division)

4. **LankaPay (Pvt) Ltd – National Payment Network & GovPay Operations**
   - Primary Mandate: National clearing house, GovPay gateway operations, interbank transaction dispute coordination.
   - Customer Support: **+94 11 235 6900** | Oversight: Central Bank of Sri Lanka
   - Exact Source Subpages:
     - CEFTS Regulations & Guidelines: [https://www.lankapay.net/products/cefts/](https://www.lankapay.net/products/cefts/)
     - GovPay Platform: [https://www.govpay.lk/](https://www.govpay.lk/)

5. **Government Information Centre (GIC 1919) – Sri Lanka**
   - Primary Mandate: Central citizen inquiries on statutory procedures, traffic fine validity, and agency contacts.
   - Short Code: **1919** | Overseas: **+94 11 222 2111**
   - Exact Source Subpage:
     - GIC Citizen Service Directory: [https://gic.gov.lk/gic/index.php/en/component/org/?id=1&task=org](https://gic.gov.lk/gic/index.php/en/component/org/?id=1&task=org)

---

## 2. Playbook Catalog & Action Mapping

| Playbook ID | Playbook Title | Triggering Exposure Categories | Default Urgency | Primary Action Templates | Authoritative Evidence IDs |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`PLAYBOOK-01-MSG-PREVENTION`** | Suspicious Message Received (Unopened / No Click) | `received_message_only` | `ROUTINE` | `ACT-MSG-01`: Do Not Open Embedded Links<br>`ACT-MSG-02`: Verify via GIC 1919 / Post Office | `EVID-GIC-001`<br>`EVID-POLICE-001` |
| **`PLAYBOOK-02-LINK-OPENED`** | Link Opened Without Credential Submission | `clicked_link_only` | `ROUTINE` | `ACT-LNK-01`: Preserve Incident Evidence & Close Browser Tab<br>`ACT-LNK-02`: Check Downloads Folder (No Routine Cache Clear) | `EVID-CERT-001` |
| **`PLAYBOOK-03-NIC-IDENTITY`** | National Identity Card (NIC) / Personal Data Exposed | `entered_nic_identity`, `entered_name_contact` | `ROUTINE` | `ACT-ID-01`: Monitor for Impersonation & SIM Swaps<br>`ACT-ID-02`: Report to Dept of Registration of Persons | `EVID-CERT-001`<br>`EVID-POLICE-001` |
| **`PLAYBOOK-04-ACCOUNT-CREDENTIALS`** | Online Portal Account Credentials Exposed | `entered_account_credentials` | `URGENT` | `ACT-ACC-01`: Change Password from Clean Device<br>`ACT-ACC-02`: Revoke Active Sessions & Enable 2FA | `EVID-CERT-001` |
| **`PLAYBOOK-05-BANKING-CREDENTIALS`** | Internet / Mobile Banking Credentials Exposed | `entered_banking_credentials` | `IMMEDIATE` | `ACT-BNK-01`: Emergency Call to Bank Netbanking Desk<br>`ACT-BNK-02`: Force-Lock Online Banking Profile | `EVID-CBSL-001`<br>`EVID-CERT-001` |
| **`PLAYBOOK-06-CARD-EXPOSURE`** | Debit / Credit Card Numbers Entered | `entered_card_details` | `IMMEDIATE` | `ACT-CRD-01`: Freeze Card via Official Bank Hotline<br>`ACT-CRD-02`: Check Mini-Statement for Test Debits | `EVID-CBSL-001` |
| **`PLAYBOOK-07-OTP-PIN-EXPOSURE`** | One-Time Password (OTP) or ATM PIN Shared | `shared_otp_code`, `shared_pin` | `IMMEDIATE` | `ACT-OTP-01`: Emergency Call to Bank to Intercept Transfer<br>`ACT-OTP-02`: In-Branch Passbook & Debit Freeze | `EVID-CBSL-001`<br>`EVID-CERT-001` |
| **`PLAYBOOK-08-UNAUTHORIZED-TRANSACTION`** | Unauthorized Account Debit or Money Transferred | `observed_unauthorized_transactions`, `transferred_money` | `IMMEDIATE` | `ACT-TX-01`: Lodge Formal Transaction Dispute / Recall<br>`ACT-TX-02`: Preserve Transaction Evidence Receipts<br>`ACT-TX-03`: Lodge Police CID Cyber Crime Complaint | `EVID-CBSL-001`<br>`EVID-POLICE-001`<br>`EVID-GOVPAY-002` |
| **`PLAYBOOK-09-MALICIOUS-APP`** | Suspicious Mobile Application (.apk) Installed | `installed_app`, `downloaded_app` | `IMMEDIATE` | `ACT-APP-01`: Enable Airplane Mode (Cut Network Access)<br>`ACT-APP-02`: Uninstall in Android Safe Mode (Technical Aid Fallback) | `EVID-CERT-001` |
| **`PLAYBOOK-10-REMOTE-ACCESS`** | Remote Access Granted (AnyDesk / TeamViewer) | `granted_remote_access`, `granted_permissions` | `IMMEDIATE` | `ACT-REM-01`: Disconnect WiFi/Data & Terminate App<br>`ACT-REM-02`: Change Online Passwords from 2nd Device | `EVID-CERT-001` |
| **`PLAYBOOK-11-UNKNOWN-EXPOSURE`** | Uncertain / Ambiguous Submission | `unsure_exposure` | `ROUTINE` | `ACT-UNK-01`: Review Bank Balances & Transaction Alerts<br>`ACT-UNK-02`: Precautionary Password Rotation | `EVID-CERT-001`<br>`EVID-CBSL-001` |
| **`PLAYBOOK-12-GOV-IMPERSONATION-REPORT`** | Government-Service Impersonation Reporting | All active compromise categories | `ROUTINE` | `ACT-REP-01`: Submit Phishing URL to Sri Lanka CERT (101)<br>`ACT-REP-02`: File Report with Police CID Cyber Crime | `EVID-CERT-001`<br>`EVID-POLICE-001` |

---

## 3. Commercial Bank Contact Catalog & Verification Guidance

When a citizen reports entering card or banking credentials, `backend/app/agent/planner.py` customizes recovery task titles and descriptions using the verified 24/7 card operations hotline.

> **Independent Verification Rule:** Always verify phone numbers directly on the back of your physical plastic bank card or official printed bank statements. Never dial numbers sent in unsolicited SMS messages.

| Commercial Bank Name | 24/7 Card Operations Hotline | General Customer Care | Exact Official Contact Subpage |
| :--- | :--- | :--- | :--- |
| **Commercial Bank of Ceylon (COMBANK)** | `+94 11 235 3596` | `+94 11 235 3353` | [https://www.combank.lk/contact-us](https://www.combank.lk/contact-us) |
| **Bank of Ceylon (BOC)** | `+94 11 220 4444` | `1975` (Toll-Free in SL) | [https://www.boc.lk/contact-us](https://www.boc.lk/contact-us) |
| **People's Bank** | `+94 11 249 0490` | `1961` (24/7) | [https://www.peoplesbank.lk/contact-us/](https://www.peoplesbank.lk/contact-us/) |
| **Hatton National Bank (HNB)** | `+94 11 292 1921` | `+94 11 292 1921` | [https://www.hnb.net/contact-us](https://www.hnb.net/contact-us) |
| **Sampath Bank** | `+94 11 230 3050` | `+94 11 230 3050` | [https://www.sampath.lk/contact-us](https://www.sampath.lk/contact-us) |
| **Seylan Bank** | `+94 11 200 8888` | `+94 11 200 8888` | [https://www.seylan.lk/contact-us](https://www.seylan.lk/contact-us) |
| **National Development Bank (NDB)** | `+94 11 244 8888` | `+94 11 244 8888` | [https://www.ndbbank.com/contact-us](https://www.ndbbank.com/contact-us) |
| **Nations Trust Bank (NTB)** | `+94 11 471 1411` | `+94 11 471 1411` | [https://www.nationstrust.com/contact-us](https://www.nationstrust.com/contact-us) |

---

## 4. Limitations & Citizen Safe Harbors

1. **Non-Execution Boundary:** GovLink Rescue AI does not possess API access to commercial bank cores. It cannot automatically freeze cards, alter PINs, or reverse interbank wires. All actions require citizen initiation via verified numbers.
2. **Legal Advice Disclaimer:** Advisory playbooks do not constitute legal counsel. Citizens experiencing substantial monetary theft are directed to lodge formal statements at their local Police Station or CID headquarters (Fourth Floor, New Secretariat Building, Colombo 01).
3. **No Guaranteed Fund Recovery:** Interbank electronic fund transfers via LankaPay CEFTS settle in real-time. Once cleared, funds can only be returned if the recipient bank and account holder cooperate with an interbank recall. Card chargebacks depend on scheme rules, fraud timing, and merchant cooperation.
4. **Device Remediation:** The system does NOT recommend routine factory resets or routine browser data clearing, which destroys vital incident evidence. If an unverified app retains persistent privileges, citizens are advised to seek qualified technical assistance.
