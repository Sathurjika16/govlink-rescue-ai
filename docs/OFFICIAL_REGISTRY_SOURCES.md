# GovLink Rescue AI – Authoritative Government Registry Sources & Evidence Log

**Team:** TriNex  
**Project:** GovLink Rescue AI  
**Competition:** InnovaX 1.0 – Agentic AI Competition  
**Document Classification:** Primary Evidence Audit Log  
**Last Audited:** 2026-11-28  

---

## 1. Registry Data Source Policy

To protect Sri Lankan citizens from phishing and impersonation scams, the **GovLink Rescue AI Official Services Registry** strictly adheres to an evidence-grounded source inclusion policy:

1. **Authoritative Sources Only:** Records are established exclusively from primary Sri Lankan statutory notices, official government web portals, Central Bank of Sri Lanka circulars, and departmental gazettes. Third-party directories, blog posts, commercial SEO listings, and unverified user submissions are strictly excluded.
2. **Individual Hostname Verification:** Every hostname (including `www` subdomains and administrative subdomains) is audited independently. No wildcard inheritance or unverified subdomain trust is permitted.
3. **Explicit Procedural Verification:** Informational portals are strictly differentiated from payment gateways. Stating that an organization operates a website does not certify it as an authorized financial processing portal.
4. **Scheduled Freshness Audits:** Every evidence item carries a mandatory `verified_at` timestamp and a `review_due_at` expiration date (6-month audit cycle). Records past their review date are flagged as `stale_evidence`.

---

## 2. Authoritative Evidence Log

### Service 1: GovPay Electronic Government Payment Platform (`govpay_traffic_fines`)

- **Evidence ID:** `EVID-GOVPAY-001`
  - **Source Title:** LankaPay Official GovPay Platform Specification & Government Services Overview
  - **Authoritative Source URL:** [https://www.lankapay.net/products-and-services/government-payments-govpay/](https://www.lankapay.net/products-and-services/government-payments-govpay/)
  - **Verified Hostnames:** `govpay.lk`, `www.govpay.lk`, `lankapay.net`, `www.lankapay.net`
  - **Supporting Statement:** GovPay operates as Sri Lanka's national payment network gateway connecting commercial banking customers directly to government departments, including the electronic settlement of police spot fines.
  - **Publication Date:** 2024-01-15
  - **Verified Date:** 2026-11-28
  - **Review Due Date:** 2027-05-28
  - **Verification Status:** `verified`
  - **Statutory Payment Methods:** LankaPay online gateway, participating commercial banking apps, post office counters, and divisional secretariat counters.
  - **Documented Fraudulent Methods:** Direct transfers to private personal accounts, cryptocurrency (Bitcoin, USDT), gift cards, WhatsApp direct payment links.
  - **Procedural Limitations:** Online traffic fine payment pilot is active in participating Western Province police jurisdictions; universal payment remains physical at any Post Office islandwide.

- **Evidence ID:** `EVID-GOVPAY-002`
  - **Source Title:** Central Bank of Sri Lanka (CBSL) National Payment System Oversight
  - **Authoritative Source URL:** [https://www.cbsl.gov.lk/en/payments/national-payment-system](https://www.cbsl.gov.lk/en/payments/national-payment-system)
  - **Supporting Statement:** LankaPay (Pvt) Ltd is licensed and regulated under the Payment and Settlement Systems Act, No. 28 of 2005, to operate the national electronic payment switch for public sector settlements.
  - **Publication Date:** 2023-11-10
  - **Verified Date:** 2026-11-28
  - **Review Due Date:** 2027-05-28
  - **Verification Status:** `verified`
  - **Procedural Limitations:** None.

---

### Service 2: Sri Lanka Police Department & Traffic Division (`sl_police_portal`)

- **Evidence ID:** `EVID-POLICE-001`
  - **Source Title:** Sri Lanka Police Official Portal & Spot Fine Statutory Guidelines
  - **Authoritative Source URL:** [https://www.police.lk/](https://www.police.lk/)
  - **Verified Hostnames:** `police.lk`, `www.police.lk`
  - **Supporting Statement:** Official web portal of the Sri Lanka Police Department under the Ministry of Public Security.
  - **Publication Date:** 2024-03-01
  - **Verified Date:** 2026-11-28
  - **Review Due Date:** 2027-05-28
  - **Verification Status:** `verified`
  - **Statutory Procedure:** Under the Motor Traffic Act, traffic spot fine notices carry a **14-day statutory payment period**. Payments are accepted at any Post Office or authorized GovPay gateway.
  - **Contact Separation:**
    - Police Emergency Hotline: `119`
    - General Inquiries & Police Headquarters: `+94 11 242 1111`
    - Cybercrime Reporting Division: `+94 11 232 4663`
  - **Procedural Limitations:** `police.lk` provides announcements, directories, and guidelines; it does not directly host internal card-processing merchant gateways without redirecting to verified GovPay infrastructure.

---

### Service 3: Sri Lanka CERT|CC (`sl_cert_cyber_reporting`)

- **Evidence ID:** `EVID-CERT-001`
  - **Source Title:** Sri Lanka Computer Emergency Readiness Team (Sri Lanka CERT|CC) Official Mandate
  - **Authoritative Source URL:** [https://www.cert.gov.lk/](https://www.cert.gov.lk/)
  - **Verified Hostnames:** `cert.gov.lk`, `www.cert.gov.lk`
  - **Supporting Statement:** National centre for cyber security established to handle incident coordination, public phishing advisories, and malicious domain takedown referrals.
  - **Publication Date:** 2024-02-18
  - **Verified Date:** 2026-11-28
  - **Review Due Date:** 2027-05-28
  - **Verification Status:** `verified`
  - **Statutory Procedure:** Incident reporting is a free public service. CERT never requests fees, passwords, or credit card details to file or investigate scam reports.
  - **Contact Channels:**
    - Cyber Incident Reporting Hotline: `101`
    - Incident Email: `report@cert.gov.lk`
    - General Desk: `+94 11 269 1692`
  - **Procedural Limitations:** Coordination and technical advisory body; does not process consumer payments.

---

### Service 4: Information and Communication Technology Agency of Sri Lanka (`icta_portal`)

- **Evidence ID:** `EVID-ICTA-001`
  - **Source Title:** Information and Communication Technology Agency of Sri Lanka (ICTA) Mandate
  - **Authoritative Source URL:** [https://www.icta.lk/](https://www.icta.lk/)
  - **Verified Hostnames:** `icta.lk`, `www.icta.lk`
  - **Supporting Statement:** Apex government agency for digital infrastructure, Lanka Government Cloud (LGC), and public service digital integration.
  - **Publication Date:** 2024-01-20
  - **Verified Date:** 2026-11-28
  - **Review Due Date:** 2027-05-28
  - **Verification Status:** `verified`
  - **Contact Channels:**
    - Inquiries: `+94 11 236 9099`
    - Email: `info@icta.lk`
  - **Procedural Limitations:** Oversight agency; does not collect citizen traffic fines directly.

---

### Service 5: Government Information Centre (`gic_citizen_services`)

- **Evidence ID:** `EVID-GIC-001`
  - **Source Title:** Government Information Centre (GIC) 1919 Citizen Directory
  - **Authoritative Source URL:** [https://gic.gov.lk/gic/](https://gic.gov.lk/gic/)
  - **Verified Hostnames:** `gic.gov.lk`, `www.gic.gov.lk`
  - **Supporting Statement:** Central citizen information directory providing verified procedures and contact channels for 1,200+ public services across Sri Lanka.
  - **Publication Date:** 2024-02-10
  - **Verified Date:** 2026-11-28
  - **Review Due Date:** 2027-05-28
  - **Verification Status:** `verified`
  - **Citizen Hotline:** `1919` (Operates islandwide in Sinhala, Tamil, and English).
  - **Procedural Limitations:** Purely informational and advisory directory; does not process financial transactions.

---

### Service 6: Department of Motor Traffic (`dmt_vehicle_services`)

- **Evidence ID:** `EVID-DMT-001`
  - **Source Title:** Department of Motor Traffic (DMT) Official Portal & e-Services
  - **Authoritative Source URL:** [https://dmt.gov.lk/](https://dmt.gov.lk/)
  - **Verified Hostnames:** `dmt.gov.lk`, `www.dmt.gov.lk`, `eservices.dmt.gov.lk`
  - **Supporting Statement:** Official portal of the Department of Motor Traffic under the Ministry of Transport for driving license appointments and vehicle registration records.
  - **Publication Date:** 2024-01-25
  - **Verified Date:** 2026-11-28
  - **Review Due Date:** 2027-05-28
  - **Verification Status:** `verified`
  - **Contact Channels:**
    - Hotline: `+94 11 269 4331`
    - Citizen Directory: `1919`
  - **Procedural Limitations:** Online appointments are subject to regional office quotas; revenue licensing is processed at Divisional Secretariats or approved government revenue gateways.
