"""
Automated Pytest Suite for Official Sri Lankan Government Service Registry & Verification
GovLink Rescue AI | Team TriNex | InnovaX Agentic AI Competition

Verifies:
- Registry loading, schema validation, and duplicate detection
- Exact normalized hostname matching and anti-spoofing defense
- Subdomain deception (gov.lk.attacker.example), userinfo attacks, and lookalikes
- Claimed service and fraudulent payment procedure verification
- Combined assessment rules A through F
- Preservation of machine learning score integrity (no silent zeroing)
- API endpoint backward compatibility and new registry routes
- Strict socket-level zero network requests guarantee
"""
import pytest
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient

from app.main import app
from app.services.official_registry import (
    OfficialRegistryService,
    get_official_registry_service,
    RegistryCorruptedError,
)
from app.services.service_verification import (
    ServiceVerificationService,
    normalize_hostname,
    get_service_verification_service,
)
from app.services.assessment_service import CombinedAssessmentService


@pytest.fixture(scope="module")
def client():
    """FastAPI TestClient fixture."""
    return TestClient(app)


@pytest.fixture(scope="module")
def registry_service():
    """OfficialRegistryService fixture."""
    return get_official_registry_service()


@pytest.fixture(scope="module")
def verification_service():
    """ServiceVerificationService fixture."""
    return get_service_verification_service()


# ---------------------------------------------------------------------------
# 1. Registry Loading, Integrity & Freshness Tests
# ---------------------------------------------------------------------------

def test_registry_loading_success(registry_service):
    """Verify official registry loads successfully and indexes official services."""
    assert registry_service.is_ready is True
    status = registry_service.get_status()
    assert status["ready"] is True
    assert status["total_services"] >= 5
    assert status["version"] == "1.0.0"

    # Core MVP services must exist
    service_ids = [s.service_id for s in registry_service.get_all_services()]
    assert "govpay_traffic_fines" in service_ids
    assert "sl_police_portal" in service_ids
    assert "sl_cert_cyber_reporting" in service_ids
    assert "icta_portal" in service_ids
    assert "gic_citizen_services" in service_ids


def test_registry_missing_file_handling():
    """Verify graceful handling when registry JSON file does not exist."""
    missing_service = OfficialRegistryService(registry_path=Path("non_existent_registry.json"))
    assert missing_service.is_ready is False
    assert "not found" in missing_service.get_status()["error"].lower()


def test_registry_duplicate_service_id_rejection(tmp_path):
    """Verify duplicate service IDs are detected and rejected."""
    dup_json = {
        "metadata": {
            "registry_version": "1.0.0",
            "last_updated": "2026-11-28",
            "verified_records_count": 2,
            "registry_scope": "Test",
            "data_source_policy": "Test",
        },
        "services": [
            {
                "service_id": "duplicate_id",
                "service_name": "Service 1",
                "organisation": "Org 1",
                "category": "Test",
                "description": "Desc 1",
                "verified_hostnames": ["service1.gov.lk"],
                "approved_service_paths": ["/"],
                "supported_payment_methods": ["not_applicable"],
                "unsupported_fraudulent_methods": [],
                "official_procedure": "Proc 1",
                "official_contact_channels": {},
                "evidence": [
                    {
                        "evidence_id": "EVID-001",
                        "source_url": "https://service1.gov.lk/",
                        "source_title": "Title 1",
                        "supporting_statement": "Stmt 1",
                        "verified_at": "2026-11-28",
                        "review_due_at": "2027-11-28",
                        "verification_status": "verified",
                    }
                ],
                "verification_state": "verified",
                "supported_languages": ["en"],
            },
            {
                "service_id": "duplicate_id",
                "service_name": "Service 2",
                "organisation": "Org 2",
                "category": "Test",
                "description": "Desc 2",
                "verified_hostnames": ["service2.gov.lk"],
                "approved_service_paths": ["/"],
                "supported_payment_methods": ["not_applicable"],
                "unsupported_fraudulent_methods": [],
                "official_procedure": "Proc 2",
                "official_contact_channels": {},
                "evidence": [
                    {
                        "evidence_id": "EVID-002",
                        "source_url": "https://service2.gov.lk/",
                        "source_title": "Title 2",
                        "supporting_statement": "Stmt 2",
                        "verified_at": "2026-11-28",
                        "review_due_at": "2027-11-28",
                        "verification_status": "verified",
                    }
                ],
                "verification_state": "verified",
                "supported_languages": ["en"],
            },
        ],
    }
    dup_file = tmp_path / "dup_services.json"
    import json
    with open(dup_file, "w") as f:
        json.dump(dup_json, f)

    svc = OfficialRegistryService(registry_path=dup_file)
    assert svc.is_ready is False
    assert "duplicate service_id" in svc._load_error.lower()


# ---------------------------------------------------------------------------
# 2. Secure Hostname Normalization & Anti-Spoofing Tests
# ---------------------------------------------------------------------------

def test_hostname_normalization_exact():
    """Verify standard hostnames are normalized to lowercase without trailing dots."""
    res = normalize_hostname("https://WWW.GOVPAY.LK/pay")
    assert res["normalized_hostname"] == "www.govpay.lk"
    assert res["is_valid"] is True

    res_dot = normalize_hostname("https://police.lk./")
    assert res_dot["normalized_hostname"] == "police.lk"


def test_userinfo_deception_defense():
    """Verify userinfo spoofing (gov.lk@attacker.com) extracts attacker.com, NOT gov.lk."""
    res = normalize_hostname("http://gov.lk@attacker.example/pay")
    assert res["normalized_hostname"] == "attacker.example"
    assert res["has_userinfo"] is True


def test_explicit_port_separation():
    """Verify explicit ports are separated from the hostname string."""
    res = normalize_hostname("https://treasury.gov.lk:8443/customs")
    assert res["normalized_hostname"] == "treasury.gov.lk"
    assert res["explicit_port"] == 8443


def test_exact_hostname_matching_official(verification_service):
    """Verify official primary hostnames match verified_hostname status."""
    official_urls = [
        "https://www.govpay.lk",
        "https://govpay.lk/pay",
        "https://police.lk",
        "https://www.police.lk/traffic-division",
        "https://cert.gov.lk",
        "https://www.icta.lk",
        "https://gic.gov.lk/gic/",
        "https://dmt.gov.lk",
    ]
    for url in official_urls:
        verif = verification_service.verify(url)
        assert verif["hostname_status"] == "verified_hostname"
        assert verif["matched_service"] is not None
        assert len(verif["evidence"]) > 0


def test_deceptive_subdomain_spoof_rejection(verification_service):
    """Verify subdomain spoofing (gov.lk.attacker.example) is NOT verified."""
    spoofed = "http://gov.lk.attacker.example/portal"
    verif = verification_service.verify(spoofed)
    assert verif["hostname_status"] == "unknown_hostname"
    assert verif["matched_service"] is None


def test_substring_and_lookalike_rejection(verification_service):
    """Verify lookalikes and substring matches are NOT verified."""
    lookalikes = [
        "http://govpay.example/pay",
        "http://police-gov.example",
        "http://govpay-payment.example/fine",
        "http://fake-cert.example/report",
        "http://attacker.example/www.govpay.lk",
    ]
    for url in lookalikes:
        verif = verification_service.verify(url)
        assert verif["hostname_status"] == "unknown_hostname"
        assert verif["matched_service"] is None


# ---------------------------------------------------------------------------
# 3. Government-Service Claim & Procedure Verification Tests
# ---------------------------------------------------------------------------

def test_claimed_service_and_procedure_verified(verification_service):
    """Verify matching service and approved payment method receive verified status."""
    url = "https://www.govpay.lk"
    verif = verification_service.verify(
        url=url,
        claimed_service="govpay_traffic_fines",
        claimed_payment_method="lankapay",
    )
    assert verif["hostname_status"] == "verified_hostname"
    assert verif["service_status"] == "verified_service"
    assert verif["procedure_status"] == "verified_procedure"


def test_service_mismatch_detection(verification_service):
    """Verify claiming a traffic fine service on the DMT portal flags a service mismatch."""
    url = "https://dmt.gov.lk"
    verif = verification_service.verify(
        url=url,
        claimed_service="govpay_traffic_fines",
    )
    assert verif["hostname_status"] == "verified_hostname"
    assert verif["service_status"] == "service_mismatch"
    assert len(verif["conflicting_evidence"]) > 0


def test_fraudulent_procedure_mismatch_cryptocurrency(verification_service):
    """Verify claiming cryptocurrency for traffic fines flags a fraudulent procedure mismatch."""
    url = "http://govpay-scam.example/pay"
    verif = verification_service.verify(
        url=url,
        claimed_service="govpay_traffic_fines",
        claimed_payment_method="cryptocurrency",
    )
    assert verif["procedure_status"] == "procedure_mismatch"
    assert any("cryptocurrency" in c.lower() for c in verif["conflicting_evidence"])


def test_fraudulent_procedure_mismatch_personal_bank(verification_service):
    """Verify demanding personal bank transfers for police fines is flagged as procedure mismatch."""
    url = "http://police-fine-portal.example"
    verif = verification_service.verify(
        url=url,
        claimed_service="sl_police_portal",
        claimed_payment_method="personal_bank_transfer",
    )
    assert verif["procedure_status"] == "procedure_mismatch"


def test_no_claim_returns_insufficient_evidence(verification_service):
    """Verify no claims submitted returns insufficient_evidence."""
    url = "https://www.govpay.lk"
    verif = verification_service.verify(url=url)
    assert verif["service_status"] == "insufficient_evidence"
    assert verif["procedure_status"] == "insufficient_evidence"


# ---------------------------------------------------------------------------
# 4. Combined Assessment Rules (Cases A through F)
# ---------------------------------------------------------------------------

def test_combined_assessment_case_a_low_ml_verified_host():
    """Case A: Low ML risk + Verified hostname."""
    ml_res = {"phishing_probability": 0.05, "risk_level": "low"}
    verif_res = {"hostname_status": "verified_hostname", "service_status": "insufficient_evidence", "procedure_status": "insufficient_evidence"}
    assessment = CombinedAssessmentService.assess(ml_res, verif_res)
    assert assessment["verdict_category"] == "verified_portal_low_risk"
    assert "currently verified registry record" in assessment["explanation"]


def test_combined_assessment_case_b_high_ml_unknown_host():
    """Case B: High ML risk + Unknown hostname."""
    ml_res = {"phishing_probability": 0.95, "risk_level": "high"}
    verif_res = {"hostname_status": "unknown_hostname", "service_status": "insufficient_evidence", "procedure_status": "insufficient_evidence"}
    assessment = CombinedAssessmentService.assess(ml_res, verif_res)
    assert assessment["verdict_category"] == "high_risk_unverified"
    assert "was not found in our current official service registry" in assessment["explanation"]


def test_combined_assessment_case_c_high_ml_verified_host_preserves_ml():
    """Case C: High ML risk + Verified hostname preserves ML score and flags anomaly."""
    ml_res = {"phishing_probability": 0.85, "risk_level": "high"}
    verif_res = {"hostname_status": "verified_hostname", "service_status": "insufficient_evidence", "procedure_status": "insufficient_evidence"}
    assessment = CombinedAssessmentService.assess(ml_res, verif_res)
    assert assessment["verdict_category"] == "verified_portal_anomaly_warning"
    assert "unusual URL characteristics" in assessment["explanation"]
    assert "not been overridden" in assessment["explanation"]


def test_combined_assessment_case_d_low_ml_unknown_host():
    """Case D: Low ML risk + Unknown hostname."""
    ml_res = {"phishing_probability": 0.10, "risk_level": "low"}
    verif_res = {"hostname_status": "unknown_hostname", "service_status": "insufficient_evidence", "procedure_status": "insufficient_evidence"}
    assessment = CombinedAssessmentService.assess(ml_res, verif_res)
    assert assessment["verdict_category"] == "unverified_hostname_low_ml"
    assert "was not found in our current official service registry" in assessment["explanation"]


def test_combined_assessment_case_e_procedure_conflict():
    """Case E: Procedure conflict overrides normal verdict."""
    ml_res = {"phishing_probability": 0.50, "risk_level": "suspicious"}
    verif_res = {
        "hostname_status": "unknown_hostname",
        "service_status": "insufficient_evidence",
        "procedure_status": "procedure_mismatch",
        "conflicting_evidence": ["Demanding gift cards is not authorized."],
    }
    assessment = CombinedAssessmentService.assess(ml_res, verif_res)
    assert assessment["verdict_category"] == "procedural_conflict"
    assert "do not authorize payment via cryptocurrency" in assessment["recommended_action"]


def test_combined_assessment_case_f_registry_unavailable():
    """Case F: Registry unavailable fallback."""
    ml_res = {"phishing_probability": 0.20, "risk_level": "low"}
    verif_res = {"hostname_status": "registry_unavailable", "service_status": "insufficient_evidence", "procedure_status": "insufficient_evidence"}
    assessment = CombinedAssessmentService.assess(ml_res, verif_res)
    assert assessment["verdict_category"] == "verification_incomplete"
    assert "Do not rely on machine learning scores alone" in assessment["explanation"]


def test_stale_evidence_verification_and_assessment_fallback(tmp_path):
    """Verify stale evidence flags stale_evidence status and verification_incomplete verdict."""
    import json
    stale_json = {
        "metadata": {
            "registry_version": "1.0.0",
            "last_updated": "2020-01-01",
            "verified_records_count": 1,
            "registry_scope": "Stale Test",
            "data_source_policy": "Test",
        },
        "services": [
            {
                "service_id": "stale_service",
                "service_name": "Stale Government Service",
                "organisation": "Ministry of Test",
                "category": "Test",
                "description": "Test Service with expired evidence",
                "verified_hostnames": ["stale.gov.lk"],
                "approved_service_paths": ["/"],
                "supported_payment_methods": ["post_office_counter"],
                "unsupported_fraudulent_methods": ["crypto"],
                "official_procedure": "Standard statutory procedure.",
                "official_contact_channels": {},
                "evidence": [
                    {
                        "evidence_id": "EVID-STALE-001",
                        "source_url": "https://stale.gov.lk/",
                        "source_title": "Stale Source",
                        "supporting_statement": "Historical evidence statement.",
                        "verified_at": "2020-01-01",
                        "review_due_at": "2020-07-01",
                        "verification_status": "verified",
                    }
                ],
                "verification_state": "verified",
                "supported_languages": ["en"],
            }
        ],
    }
    stale_file = tmp_path / "stale_registry.json"
    with open(stale_file, "w", encoding="utf-8") as f:
        json.dump(stale_json, f)

    stale_registry = OfficialRegistryService(registry_path=stale_file)
    assert stale_registry.is_ready is True
    assert stale_registry.is_service_stale("stale_service") is True

    verifier = ServiceVerificationService(registry_service=stale_registry)
    result = verifier.verify("https://stale.gov.lk/service")
    assert result["hostname_status"] == "stale_evidence"
    assert result["verification_status"] == "stale_evidence"

    # Assess with ML low risk: should trigger Case F verification_incomplete
    ml_res = {"phishing_probability": 0.05, "risk_level": "low"}
    combined = CombinedAssessmentService.assess(ml_res, result)
    assert combined["verdict_category"] == "verification_incomplete"
    assert "evidence requires audit" in combined["explanation"]


def test_registry_unavailable_full_fallback():
    """Verify ServiceVerificationService returns registry_unavailable when registry is unready."""
    unready_registry = OfficialRegistryService(registry_path=Path("non_existent_path.json"))
    assert unready_registry.is_ready is False

    verifier = ServiceVerificationService(registry_service=unready_registry)
    result = verifier.verify("https://www.govpay.lk")
    assert result["hostname_status"] == "registry_unavailable"
    assert result["verification_status"] == "registry_unavailable"

    ml_res = {"phishing_probability": 0.05, "risk_level": "low"}
    combined = CombinedAssessmentService.assess(ml_res, result)
    assert combined["verdict_category"] == "verification_incomplete"


# ---------------------------------------------------------------------------
# 5. FastAPI Endpoints & Backward Compatibility Tests
# ---------------------------------------------------------------------------

def test_api_scan_url_backward_compatibility(client):
    """Verify POST /api/v1/scan-url works seamlessly with URL-only payloads."""
    response = client.post("/api/v1/scan-url", json={"url": "https://www.gov.lk"})
    assert response.status_code == 200
    data = response.json()
    assert "hostname" in data
    assert "phishing_probability" in data
    assert "official_verification" in data
    assert "combined_assessment" in data
    assert "recommended_action" in data


def test_api_scan_url_with_full_claims(client):
    """Verify POST /api/v1/scan-url accepts claims and evaluates procedure mismatch."""
    payload = {
        "url": "http://govpay-fake.example/pay",
        "claimed_service": "govpay_traffic_fines",
        "claimed_payment_method": "cryptocurrency",
    }
    response = client.post("/api/v1/scan-url", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["official_verification"]["procedure_status"] == "procedure_mismatch"
    assert data["combined_assessment"]["verdict_category"] == "procedural_conflict"


def test_api_list_official_services(client):
    """Verify GET /api/v1/registry/services returns the active official services."""
    response = client.get("/api/v1/registry/services")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 5
    ids = [s["service_id"] for s in data]
    assert "govpay_traffic_fines" in ids


def test_api_registry_status(client):
    """Verify GET /api/v1/registry/status reports ready state and metadata."""
    response = client.get("/api/v1/registry/status")
    assert response.status_code == 200
    data = response.json()
    assert data["ready"] is True
    assert data["version"] == "1.0.0"
    assert data["total_services"] >= 5


def test_zero_network_calls_during_registry_verification(client):
    """Verify runtime verification executes strictly with zero socket connections."""
    def block_network(*args, **kwargs):
        raise AssertionError("Network socket connection attempted during registry verification!")

    with patch("socket.create_connection", side_effect=block_network), \
         patch("socket.getaddrinfo", side_effect=block_network), \
         patch("urllib.request.urlopen", side_effect=block_network):

        payload = {
            "url": "https://www.police.lk/traffic",
            "claimed_service": "sl_police_portal",
            "claimed_payment_method": "post_office_counter",
        }
        response = client.post("/api/v1/scan-url", json=payload)
        assert response.status_code == 200
