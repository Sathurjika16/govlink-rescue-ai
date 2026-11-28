"""
GovLink Rescue AI - In-Memory Recovery Session Management Service
Team TriNex | InnovaX Agentic AI Competition

Manages temporary citizen recovery sessions in application memory.
- Concurrency-safe access using threading.Lock.
- Automatic TTL expiration (default 60 minutes).
- Capacity management: maximum 500 concurrent sessions.
- Explicit session deletion for citizen privacy.
"""
import time
import logging
import threading
from datetime import datetime, timezone
from typing import Dict, Optional, List

from app.agent.state import AgentSessionState

logger = logging.getLogger("govlink.session_service")


class RecoverySessionService:
    """
    Thread-safe in-memory session manager with TTL pruning and capacity controls.
    """

    MAX_SESSIONS = 500
    SESSION_TTL_SECONDS = 3600  # 60 minutes

    def __init__(self):
        self._sessions: Dict[str, AgentSessionState] = {}
        self._access_times: Dict[str, float] = {}
        self._lock = threading.Lock()

    def create_session(self, initial_state: AgentSessionState) -> AgentSessionState:
        """Stores a newly created session in memory."""
        with self._lock:
            self._prune_if_needed()
            sid = initial_state.session_id
            self._sessions[sid] = initial_state
            self._access_times[sid] = time.time()
            return initial_state

    def get_session(self, session_id: str) -> Optional[AgentSessionState]:
        """Retrieves an active session by ID and refreshes access time."""
        with self._lock:
            state = self._sessions.get(session_id)
            if not state:
                return None

            # Check expiration
            last_access = self._access_times.get(session_id, 0)
            if (time.time() - last_access) > self.SESSION_TTL_SECONDS:
                self._delete_session_internal(session_id)
                logger.info("Session %s expired and was pruned", session_id)
                return None

            self._access_times[session_id] = time.time()
            return state

    def save_session(self, state: AgentSessionState) -> None:
        """Updates an existing session."""
        with self._lock:
            sid = state.session_id
            self._sessions[sid] = state
            self._access_times[sid] = time.time()

    def delete_session(self, session_id: str) -> bool:
        """Deletes a session from memory."""
        with self._lock:
            return self._delete_session_internal(session_id)

    def _delete_session_internal(self, session_id: str) -> bool:
        existed = session_id in self._sessions
        self._sessions.pop(session_id, None)
        self._access_times.pop(session_id, None)
        return existed

    def count_active_sessions(self) -> int:
        """Returns the number of active sessions in memory."""
        with self._lock:
            now = time.time()
            expired_ids = [
                sid for sid, atime in self._access_times.items()
                if (now - atime) > self.SESSION_TTL_SECONDS
            ]
            for sid in expired_ids:
                self._delete_session_internal(sid)
            return len(self._sessions)

    def _prune_if_needed(self) -> None:
        """Removes expired or least-recently-accessed sessions if capacity is reached."""
        now = time.time()
        # 1. Prune expired
        expired_ids = [
            sid for sid, atime in self._access_times.items()
            if (now - atime) > self.SESSION_TTL_SECONDS
        ]
        for sid in expired_ids:
            self._delete_session_internal(sid)

        # 2. Prune LRU if still over capacity
        if len(self._sessions) >= self.MAX_SESSIONS:
            sorted_by_time = sorted(self._access_times.items(), key=lambda x: x[1])
            # Evict oldest 10%
            evict_count = max(1, self.MAX_SESSIONS // 10)
            for sid, _ in sorted_by_time[:evict_count]:
                self._delete_session_internal(sid)


# Global singleton instance
_session_service_instance: Optional[RecoverySessionService] = None


def get_recovery_session_service() -> RecoverySessionService:
    """Returns singleton instance of RecoverySessionService."""
    global _session_service_instance
    if _session_service_instance is None:
        _session_service_instance = RecoverySessionService()
    return _session_service_instance


def reset_recovery_session_service() -> None:
    """Resets session store (useful for unit tests)."""
    global _session_service_instance
    _session_service_instance = None
