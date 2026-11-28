"""
Local URL Phishing Predictor Module
GovLink Rescue AI | Team TriNex | InnovaX Agentic AI Competition

Loads the serialized Random Forest model pipeline, extracts 18 offline features,
computes phishing probability, assigns risk tiers (LOW, SUSPICIOUS, HIGH),
and formats predictions safely without external network calls.
"""
import os
import sys
import json
import argparse
from pathlib import Path
from typing import Dict, Any, Optional
import joblib
import numpy as np

# Ensure project root in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from machine_learning.src.feature_extractor import URLFeatureExtractor

DEFAULT_MODEL_PATH = PROJECT_ROOT / "machine_learning" / "artifacts" / "phishing_model.joblib"
DEFAULT_META_PATH = PROJECT_ROOT / "machine_learning" / "artifacts" / "model_metadata.json"


class PhishingURLPredictor:
    """
    Production-ready offline phishing URL predictor.
    Loads the trained model and performs inference using URL-only features.
    """

    def __init__(self, model_path: Optional[Path] = None, metadata_path: Optional[Path] = None):
        self.model_path = Path(model_path or DEFAULT_MODEL_PATH)
        self.metadata_path = Path(metadata_path or DEFAULT_META_PATH)
        
        if not self.model_path.exists():
            raise FileNotFoundError(f"Model artifact not found at {self.model_path}. Run train_and_evaluate.py first.")

        # Load model and metadata
        self.model = joblib.load(self.model_path)
        self.metadata = {}
        if self.metadata_path.exists():
            with open(self.metadata_path, "r") as f:
                self.metadata = json.load(f)

        self.extractor = URLFeatureExtractor()
        self.feature_names = self.extractor.FEATURE_NAMES

        # Risk thresholds from metadata or defaults
        thresh = self.metadata.get("risk_thresholds", {})
        self.tau_low = thresh.get("tau_low", 0.25)
        self.tau_high = thresh.get("tau_high", 0.70)

    def predict(self, url: Optional[str]) -> Dict[str, Any]:
        """
        Analyze a URL string and predict phishing risk.

        Args:
            url: The target URL string.

        Returns:
            Dict containing predicted class, probability, risk tier, and extracted features.
        """
        # Handle empty or invalid inputs safely
        if not url or not isinstance(url, str) or not url.strip():
            return {
                "url": url or "",
                "is_valid": False,
                "predicted_label": 0,
                "classification": "legitimate",
                "phishing_probability": 0.0,
                "risk_tier": "LOW",
                "risk_score_percent": 0.0,
                "disclaimer": "Invalid or empty URL string.",
                "features": {f: 0.0 for f in self.feature_names},
            }

        clean_url = url.strip()

        # Extract features (100% offline)
        features_dict = self.extractor.extract_features(clean_url)
        feature_vector = np.array([[features_dict[col] for col in self.feature_names]], dtype=float)

        # Compute probability
        if hasattr(self.model, "predict_proba"):
            probs = self.model.predict_proba(feature_vector)[0]
            # In our training: class 1 = Phishing, class 0 = Legitimate
            pos_idx = list(self.model.classes_).index(1) if hasattr(self.model, "classes_") else 1
            phishing_prob = float(probs[pos_idx])
        else:
            pred = self.model.predict(feature_vector)[0]
            phishing_prob = float(pred)

        # Risk Tier Classification based on empirical threshold sweep
        if phishing_prob < self.tau_low:
            risk_tier = "LOW"
            classification = "legitimate"
            guidance = "No obvious structural phishing signals detected. (Disclaimer: Not guaranteed safe; always verify official government services)."
        elif phishing_prob < self.tau_high:
            risk_tier = "SUSPICIOUS"
            classification = "suspicious"
            guidance = "Moderate or ambiguous scam indicators detected. Exercise caution and verify via official portals before submitting data."
        else:
            risk_tier = "HIGH"
            classification = "phishing"
            guidance = "High-confidence impersonation or phishing patterns detected. Do not share credentials, OTPs, or payment information."

        # Extract top suspicious indicators for explainability
        reasons = []
        if features_dict.get("is_ip_address", 0.0) == 1.0:
            reasons.append("Hostname is a raw IP address instead of an official domain.")
        if features_dict.get("suspicious_keyword_count", 0.0) > 0:
            reasons.append(f"Contains {int(features_dict['suspicious_keyword_count'])} high-risk impersonation keyword(s).")
        if features_dict.get("has_punycode", 0.0) == 1.0:
            reasons.append("Punycode (xn--) detected; possible lookalike / homoglyph attack.")
        if features_dict.get("has_https", 1.0) == 0.0:
            reasons.append("Insecure plain HTTP connection.")
        if features_dict.get("has_explicit_port", 0.0) == 1.0:
            reasons.append("Non-standard explicit port specified in URL.")
        if features_dict.get("num_subdomains", 0.0) >= 3:
            reasons.append("Excessive subdomain depth; common in brand spoofing.")
        if features_dict.get("url_length", 0.0) > 100:
            reasons.append(f"Unusually long URL ({int(features_dict['url_length'])} characters).")

        return {
            "url": clean_url,
            "is_valid": True,
            "predicted_label": 1 if phishing_prob >= 0.50 else 0,
            "classification": classification,
            "phishing_probability": round(phishing_prob, 4),
            "risk_score_percent": round(phishing_prob * 100, 2),
            "risk_tier": risk_tier,
            "guidance": guidance,
            "contributing_factors": reasons,
            "domain_group": self.extractor.extract_domain_group(clean_url),
            "features": features_dict,
        }


def cli_demo():
    parser = argparse.ArgumentParser(description="GovLink Rescue AI - Phishing URL Predictor CLI")
    parser.add_argument("--url", type=str, required=True, help="URL to inspect for phishing risk")
    args = parser.parse_args()

    predictor = PhishingURLPredictor()
    result = predictor.predict(args.url)

    print("\n" + "=" * 60)
    print("GovLink Rescue AI - Phishing Risk Assessment Result")
    print("=" * 60)
    print(f"URL:                  {result['url']}")
    print(f"Risk Tier:            [{result['risk_tier']}]")
    print(f"Phishing Probability: {result['phishing_probability']} ({result['risk_score_percent']}%)")
    print(f"Classification:       {result['classification'].upper()}")
    print(f"Domain Group:         {result['domain_group']}")
    print(f"Guidance:             {result['guidance']}")
    if result["contributing_factors"]:
        print("\nKey Contributing Risk Factors:")
        for factor in result["contributing_factors"]:
            print(f"  * {factor}")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    cli_demo()
