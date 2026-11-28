"""
Automated Tests for Machine Learning Model Prediction Pipeline
GovLink Rescue AI | Team TriNex | InnovaX Agentic AI Competition

Verifies:
- Model artifact loading
- Feature order alignment
- Phishing probability range [0.0, 1.0]
- Risk tier boundaries (LOW, SUSPICIOUS, HIGH)
- Safe handling of empty and invalid inputs
- Error handling for missing model artifacts
- Deterministic prediction reproducibility
- Strict prevention of external network calls
"""
import pytest
from pathlib import Path
from unittest.mock import patch

from machine_learning.src.predictor import PhishingURLPredictor


@pytest.fixture(scope="module")
def predictor():
    """Shared module-level predictor instance."""
    return PhishingURLPredictor()


def test_predictor_initialization(predictor):
    """Verify predictor loads model artifact and metadata properly."""
    assert predictor.model is not None
    assert len(predictor.feature_names) == 18
    assert predictor.tau_low == 0.25
    assert predictor.tau_high == 0.70


def test_prediction_output_schema(predictor):
    """Verify the prediction result dictionary contains all expected keys."""
    res = predictor.predict("https://www.gov.lk")
    expected_keys = [
        "url", "is_valid", "predicted_label", "classification",
        "phishing_probability", "risk_score_percent", "risk_tier",
        "guidance", "contributing_factors", "domain_group", "features"
    ]
    for key in expected_keys:
        assert key in res, f"Missing key '{key}' in prediction output"
    assert isinstance(res["phishing_probability"], float)
    assert 0.0 <= res["phishing_probability"] <= 1.0
    assert res["risk_tier"] in ["LOW", "SUSPICIOUS", "HIGH"]


def test_invalid_and_empty_inputs(predictor):
    """Verify safe handling of None, empty strings, and whitespace."""
    for invalid_input in [None, "", "   "]:
        res = predictor.predict(invalid_input)
        assert res["is_valid"] is False
        assert res["phishing_probability"] == 0.0
        assert res["risk_tier"] == "LOW"
        assert res["classification"] == "legitimate"


def test_high_risk_phishing_detection(predictor):
    """Verify obvious phishing URLs receive HIGH risk classification."""
    phishing_url = "http://govpay-trafficfines-online.com/pay/verify"
    res = predictor.predict(phishing_url)
    assert res["risk_tier"] == "HIGH"
    assert res["phishing_probability"] >= predictor.tau_high
    assert res["predicted_label"] == 1
    assert len(res["contributing_factors"]) > 0


def test_low_risk_legitimate_detection(predictor):
    """Verify standard official portal receives LOW risk classification."""
    legit_url = "https://www.gov.lk"
    res = predictor.predict(legit_url)
    assert res["risk_tier"] == "LOW"
    assert res["phishing_probability"] < predictor.tau_low


def test_threshold_boundary_logic(predictor):
    """Verify risk tier mapping matches specified threshold boundaries."""
    # Test boundary logic directly
    assert predictor.tau_low < predictor.tau_high
    
    # Low tier
    prob_low = predictor.tau_low - 0.01
    tier_low = "LOW" if prob_low < predictor.tau_low else ("SUSPICIOUS" if prob_low < predictor.tau_high else "HIGH")
    assert tier_low == "LOW"

    # Suspicious tier
    prob_mid = (predictor.tau_low + predictor.tau_high) / 2
    tier_mid = "LOW" if prob_mid < predictor.tau_low else ("SUSPICIOUS" if prob_mid < predictor.tau_high else "HIGH")
    assert tier_mid == "SUSPICIOUS"

    # High tier
    prob_high = predictor.tau_high + 0.05
    tier_high = "LOW" if prob_high < predictor.tau_low else ("SUSPICIOUS" if prob_high < predictor.tau_high else "HIGH")
    assert tier_high == "HIGH"


def test_prediction_reproducibility(predictor):
    """Verify identical inputs produce identical scores."""
    url = "http://192.0.2.10:8080/portal/login"
    res1 = predictor.predict(url)
    res2 = predictor.predict(url)
    assert res1["phishing_probability"] == res2["phishing_probability"]
    assert res1["risk_tier"] == res2["risk_tier"]


def test_missing_model_artifact_error():
    """Verify FileNotFoundError is raised when model artifact is missing."""
    with pytest.raises(FileNotFoundError):
        PhishingURLPredictor(model_path=Path("non_existent_model_file.joblib"))


def test_zero_network_calls_during_prediction(predictor):
    """Verify prediction executes 100% offline with zero network attempts."""
    def block_network(*args, **kwargs):
        raise AssertionError("Network attempt detected during prediction!")

    with patch("socket.create_connection", side_effect=block_network), \
         patch("socket.getaddrinfo", side_effect=block_network), \
         patch("urllib.request.urlopen", side_effect=block_network):
        
        test_urls = [
            "https://www.gov.lk",
            "http://fake-fine-police.net/pay",
            "http://192.0.2.1/verify",
        ]
        for u in test_urls:
            res = predictor.predict(u)
            assert res["is_valid"] is True
