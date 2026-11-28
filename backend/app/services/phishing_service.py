"""
GovLink Rescue AI - Phishing Prediction Backend Service
Team TriNex | InnovaX Agentic AI Competition

Encapsulates machine learning model inference, lifecycle management,
and health/readiness reporting.
- Loads the trained Random Forest model once as a cached singleton.
- Resolves model artifacts reliably across working directories.
- Strictly executes 100% offline with zero external network calls.
- Sanitizes logging to protect citizen privacy (no sensitive query params).
- Returns estimated probability scores with explicit safety disclaimers.
"""
import os
import sys
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional
from urllib.parse import urlparse

# Ensure project root is in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from machine_learning.src.predictor import PhishingURLPredictor
from machine_learning.src.feature_extractor import URLFeatureExtractor

logger = logging.getLogger("govlink.phishing_service")

# Default artifact locations
DEFAULT_MODEL_PATH = PROJECT_ROOT / "machine_learning" / "artifacts" / "phishing_model.joblib"
DEFAULT_META_PATH = PROJECT_ROOT / "machine_learning" / "artifacts" / "model_metadata.json"


class PhishingServiceError(Exception):
    """Base exception for phishing service errors."""
    pass


class ModelNotReadyError(PhishingServiceError):
    """Raised when the ML model cannot be loaded or is not ready."""
    pass


class PhishingPredictionService:
    """
    Singleton service managing the lifecycle and inference of the phishing model.
    """

    def __init__(self, model_path: Optional[Path] = None, metadata_path: Optional[Path] = None):
        self.model_path = Path(model_path or DEFAULT_MODEL_PATH)
        self.metadata_path = Path(metadata_path or DEFAULT_META_PATH)
        self.predictor: Optional[PhishingURLPredictor] = None
        self._is_ready: bool = False
        self._load_error: Optional[str] = None
        
        self._initialize_model()

    def _initialize_model(self) -> None:
        """Loads and verifies the model artifact."""
        try:
            if not self.model_path.exists():
                raise FileNotFoundError(f"Model artifact not found at: {self.model_path}")
            
            # Load using trusted local predictor
            self.predictor = PhishingURLPredictor(
                model_path=self.model_path,
                metadata_path=self.metadata_path,
            )
            self._is_ready = True
            self._load_error = None
            logger.info("Phishing prediction model initialized successfully from %s", self.model_path.name)
        except Exception as e:
            self._is_ready = False
            self._load_error = str(e)
            self.predictor = None
            logger.error("Failed to initialize phishing prediction model: %s", e)

    @property
    def is_ready(self) -> bool:
        """Returns True if the ML model is loaded and ready to serve predictions."""
        return self._is_ready and self.predictor is not None

    def get_status(self) -> Dict[str, Any]:
        """Returns service readiness status and model metadata."""
        if not self.is_ready:
            return {
                "ready": False,
                "status": "unavailable",
                "error": self._load_error or "Model is not loaded",
                "model_name": None,
                "model_version": None,
            }
        
        meta = self.predictor.metadata if self.predictor else {}
        return {
            "ready": True,
            "status": "ready",
            "model_name": meta.get("model_name", "GovLink Rescue AI - Phishing URL Detector"),
            "model_version": meta.get("version", "1.0.0"),
            "model_type": meta.get("model_type", "RandomForestClassifier"),
            "feature_count": len(self.predictor.feature_names) if self.predictor else 0,
            "thresholds": {
                "tau_low": self.predictor.tau_low if self.predictor else 0.25,
                "tau_high": self.predictor.tau_high if self.predictor else 0.70,
            },
        }

    def scan_url(self, raw_url: str) -> Dict[str, Any]:
        """
        Analyzes a URL string and predicts phishing risk.

        Args:
            raw_url: Input URL string.

        Returns:
            Dict conforming to the URL scan response schema.

        Raises:
            ModelNotReadyError: If model is not loaded.
        """
        if not self.is_ready or self.predictor is None:
            raise ModelNotReadyError("Phishing detection model is currently unavailable.")

        clean_url = raw_url.strip()

        # Handle schemeless inputs consistently with Phase 2A URLFeatureExtractor
        # If no scheme is present, normalize by prepending 'http://' for parsing
        normalized_url = clean_url
        if "://" not in clean_url:
            normalized_url = f"http://{clean_url}"

        # Safe parsing to extract hostname for response
        try:
            parsed = urlparse(normalized_url)
            hostname = parsed.hostname or parsed.netloc.split(":")[0] or "unknown"
        except Exception:
            hostname = "unresolved_hostname"

        # Execute 100% offline model inference
        prediction_result = self.predictor.predict(normalized_url)

        phishing_prob = float(prediction_result["phishing_probability"])
        risk_tier = prediction_result["risk_tier"]  # LOW, SUSPICIOUS, HIGH

        # Map risk tier to API schema values
        risk_level_map = {
            "LOW": "low",
            "SUSPICIOUS": "suspicious",
            "HIGH": "high",
        }
        api_risk_level = risk_level_map.get(risk_tier, "suspicious")
        
        # Binary prediction label based on 0.50 threshold
        api_prediction = "phishing" if phishing_prob >= 0.50 else "legitimate"

        # Model information from metadata
        meta = self.predictor.metadata
        model_name = meta.get("model_name", "GovLink Rescue AI - Phishing URL Detector")
        model_version = meta.get("version", "1.0.0")

        # Sanitize logging: Log ONLY hostname, risk level, and score (NEVER query parameters or tokens)
        logger.info(
            "Scan completed for host '%s' -> Risk: %s, Score: %.4f",
            hostname,
            api_risk_level,
            phishing_prob,
        )

        return {
            "hostname": hostname,
            "phishing_probability": phishing_prob,
            "risk_level": api_risk_level,
            "prediction": api_prediction,
            "model_name": model_name,
            "model_version": model_version,
            "risk_indicators": prediction_result.get("contributing_factors", []),
            "verification_status": "not_checked",
            "disclaimer": "This is an ML-based risk estimate, not a guarantee of website safety.",
        }


# Global cached service instance
_phishing_service_instance: Optional[PhishingPredictionService] = None


def get_phishing_service() -> PhishingPredictionService:
    """Returns the singleton instance of the PhishingPredictionService."""
    global _phishing_service_instance
    if _phishing_service_instance is None:
        _phishing_service_instance = PhishingPredictionService()
    return _phishing_service_instance


def reset_phishing_service() -> None:
    """Resets the singleton instance (useful for unit testing and failure recovery)."""
    global _phishing_service_instance
    _phishing_service_instance = None
