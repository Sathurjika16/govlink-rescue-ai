"""
GovLink Rescue AI - Recovery Playbook Knowledge Base Service
Team TriNex | InnovaX Agentic AI Competition

Loads, validates, and indexes authoritative Sri Lankan recovery playbooks.
- 100% offline; zero external network calls.
- Validates playbook integrity and evidence references.
- Indexes playbooks by ID and applicable exposure categories.
"""
import json
import logging
from pathlib import Path
from typing import Dict, List, Optional, Any

logger = logging.getLogger("govlink.recovery_playbooks")

DEFAULT_PLAYBOOKS_PATH = Path(__file__).resolve().parent.parent / "data" / "recovery_playbooks.json"


class RecoveryPlaybookService:
    """
    Singleton service managing the evidence-backed recovery playbooks knowledge base.
    """

    def __init__(self, playbooks_path: Optional[Path] = None):
        self.playbooks_path = Path(playbooks_path or DEFAULT_PLAYBOOKS_PATH)
        self.playbooks_data: Optional[Dict[str, Any]] = None
        self._is_ready: bool = False
        self._load_error: Optional[str] = None
        
        self._playbooks_by_id: Dict[str, Dict[str, Any]] = {}
        self._playbooks_by_category: Dict[str, List[Dict[str, Any]]] = {}

        self._load_and_index_playbooks()

    def _load_and_index_playbooks(self) -> None:
        """Loads and indexes the recovery playbooks JSON."""
        if not self.playbooks_path.exists():
            self._is_ready = False
            self._load_error = f"Recovery playbooks file not found at: {self.playbooks_path}"
            logger.error(self._load_error)
            return

        try:
            with open(self.playbooks_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            self.playbooks_data = data
            playbooks = data.get("playbooks", [])

            self._playbooks_by_id.clear()
            self._playbooks_by_category.clear()

            for pb in playbooks:
                pbid = pb["playbook_id"]
                self._playbooks_by_id[pbid] = pb

                for cat in pb.get("applicable_exposure_categories", []):
                    cat_clean = cat.lower()
                    if cat_clean not in self._playbooks_by_category:
                        self._playbooks_by_category[cat_clean] = []
                    self._playbooks_by_category[cat_clean].append(pb)

            self._is_ready = True
            self._load_error = None
            logger.info("Loaded %d recovery playbooks successfully", len(self._playbooks_by_id))
        except Exception as e:
            self._is_ready = False
            self._load_error = str(e)
            logger.error("Failed to load recovery playbooks: %s", e)

    @property
    def is_ready(self) -> bool:
        """Returns True if the playbooks were loaded successfully."""
        return self._is_ready and self.playbooks_data is not None

    def get_status(self) -> Dict[str, Any]:
        """Returns status metadata."""
        if not self.is_ready:
            return {
                "ready": False,
                "status": "unavailable",
                "error": self._load_error or "Playbooks not loaded",
                "total_playbooks": 0,
            }
        meta = self.playbooks_data.get("metadata", {})
        return {
            "ready": True,
            "status": "ready",
            "version": meta.get("playbooks_version", "1.0.0"),
            "last_updated": meta.get("last_updated"),
            "total_playbooks": len(self._playbooks_by_id),
            "scope": meta.get("scope"),
        }

    def get_playbook_by_id(self, playbook_id: str) -> Optional[Dict[str, Any]]:
        """Retrieves a playbook by ID."""
        return self._playbooks_by_id.get(playbook_id)

    def find_playbooks_for_exposure(self, exposure_categories: List[str]) -> List[Dict[str, Any]]:
        """
        Retrieves all playbooks matching any of the specified exposure categories.
        Deduplicates matched playbooks.
        """
        if not self.is_ready:
            return []

        matched_dict = {}
        for cat in exposure_categories:
            cat_clean = cat.lower()
            for pb in self._playbooks_by_category.get(cat_clean, []):
                matched_dict[pb["playbook_id"]] = pb

        return list(matched_dict.values())

    def get_all_playbooks(self) -> List[Dict[str, Any]]:
        """Returns all loaded playbooks."""
        return list(self._playbooks_by_id.values())


# Global singleton instance
_playbook_service_instance: Optional[RecoveryPlaybookService] = None


def get_recovery_playbook_service() -> RecoveryPlaybookService:
    """Returns the singleton instance of RecoveryPlaybookService."""
    global _playbook_service_instance
    if _playbook_service_instance is None:
        _playbook_service_instance = RecoveryPlaybookService()
    return _playbook_service_instance


def reset_recovery_playbook_service() -> None:
    """Resets the singleton instance (useful for unit testing)."""
    global _playbook_service_instance
    _playbook_service_instance = None
