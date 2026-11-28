"""
GovLink Rescue AI - Official Government Services Registry Service
Team TriNex | InnovaX Agentic AI Competition

Loads, validates, and indexes authoritative Sri Lankan government service records.
- 100% offline; zero external network requests.
- Validates records using Pydantic schemas.
- Rejects malformed or duplicate service records.
- Indexes services by exact normalized hostname and service identifier.
- Audits evidence staleness dynamically.
"""
import json
import logging
from pathlib import Path
from datetime import datetime, timezone
from typing import Dict, List, Optional, Any

from app.schemas.official_registry import OfficialRegistryData, OfficialServiceRecord, RegistryMetadata

logger = logging.getLogger("govlink.official_registry")

# Default registry location
DEFAULT_REGISTRY_PATH = Path(__file__).resolve().parent.parent / "data" / "official_services.json"


class RegistryError(Exception):
    """Base exception for official registry errors."""
    pass


class RegistryCorruptedError(RegistryError):
    """Raised when registry JSON is invalid or fails schema validation."""
    pass


class OfficialRegistryService:
    """
    Singleton service managing the authoritative Sri Lankan government services registry.
    """

    def __init__(self, registry_path: Optional[Path] = None):
        self.registry_path = Path(registry_path or DEFAULT_REGISTRY_PATH)
        self.registry_data: Optional[OfficialRegistryData] = None
        self._is_ready: bool = False
        self._load_error: Optional[str] = None
        
        # Indexed lookups
        self._hostname_to_services: Dict[str, List[OfficialServiceRecord]] = {}
        self._services_by_id: Dict[str, OfficialServiceRecord] = {}
        self._stale_service_ids: List[str] = []

        self._load_and_validate_registry()

    def _load_and_validate_registry(self) -> None:
        """Loads, parses, and validates the official services JSON file."""
        if not self.registry_path.exists():
            self._is_ready = False
            self._load_error = f"Registry file not found at: {self.registry_path}"
            logger.error(self._load_error)
            return

        try:
            with open(self.registry_path, "r", encoding="utf-8") as f:
                raw_json = json.load(f)

            # Validate against Pydantic schema
            validated = OfficialRegistryData(**raw_json)
            self.registry_data = validated

            # Audit duplicate service IDs and build indices
            seen_ids = set()
            today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")

            self._hostname_to_services.clear()
            self._services_by_id.clear()
            self._stale_service_ids.clear()

            for service in validated.services:
                sid = service.service_id
                if sid in seen_ids:
                    raise RegistryCorruptedError(f"Duplicate service_id detected in registry: '{sid}'")
                seen_ids.add(sid)
                self._services_by_id[sid] = service

                # Check evidence freshness
                is_stale = False
                for ev in service.evidence:
                    if ev.review_due_at < today_str:
                        is_stale = True
                        break
                if is_stale:
                    self._stale_service_ids.append(sid)

                # Index exact hostnames
                for host in service.verified_hostnames:
                    norm_host = host.strip().lower().rstrip(".")
                    if norm_host not in self._hostname_to_services:
                        self._hostname_to_services[norm_host] = []
                    self._hostname_to_services[norm_host].append(service)

            self._is_ready = True
            self._load_error = None
            logger.info(
                "Official registry loaded successfully: %d services, %d indexed hostnames",
                len(self._services_by_id),
                len(self._hostname_to_services),
            )
        except Exception as e:
            self._is_ready = False
            self._load_error = str(e)
            self.registry_data = None
            logger.error("Failed to load official registry: %s", e)

    @property
    def is_ready(self) -> bool:
        """Returns True if the registry was successfully loaded and validated."""
        return self._is_ready and self.registry_data is not None

    def get_status(self) -> Dict[str, Any]:
        """Returns registry operational status and metadata."""
        if not self.is_ready:
            return {
                "ready": False,
                "status": "unavailable",
                "error": self._load_error or "Registry not loaded",
                "version": None,
                "total_services": 0,
            }

        meta = self.registry_data.metadata
        return {
            "ready": True,
            "status": "ready",
            "version": meta.registry_version,
            "last_updated": meta.last_updated,
            "total_services": len(self._services_by_id),
            "stale_services_count": len(self._stale_service_ids),
            "scope": meta.registry_scope,
        }

    def get_service_by_id(self, service_id: str) -> Optional[OfficialServiceRecord]:
        """Retrieves a service record by its unique ID."""
        if not self.is_ready:
            return None
        return self._services_by_id.get(service_id)

    def find_services_by_hostname(self, hostname: str) -> List[OfficialServiceRecord]:
        """
        Retrieves all official services mapped to an exact normalized hostname.
        """
        if not self.is_ready or not hostname:
            return []
        norm = hostname.strip().lower().rstrip(".")
        return self._hostname_to_services.get(norm, [])

    def get_all_services(self) -> List[OfficialServiceRecord]:
        """Returns all registered official services."""
        if not self.is_ready or not self.registry_data:
            return []
        return list(self._services_by_id.values())

    def is_service_stale(self, service_id: str) -> bool:
        """Checks if a service record's evidence review date has expired."""
        return service_id in self._stale_service_ids


# Global cached service instance
_official_registry_instance: Optional[OfficialRegistryService] = None


def get_official_registry_service() -> OfficialRegistryService:
    """Returns the singleton instance of the OfficialRegistryService."""
    global _official_registry_instance
    if _official_registry_instance is None:
        _official_registry_instance = OfficialRegistryService()
    return _official_registry_instance


def reset_official_registry_service() -> None:
    """Resets the singleton instance (useful for unit testing and reload recovery)."""
    global _official_registry_instance
    _official_registry_instance = None
