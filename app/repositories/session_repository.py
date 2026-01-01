import json
import logging
from pathlib import Path
from typing import Dict, Any, Optional, List

from app.core.interfaces import ISessionRepository

logger = logging.getLogger("scimind.repository")

class SessionRepository(ISessionRepository):
    """
    Repository Pattern for managing research sessions.
    Decouples storage (JSON for now) from business logic.
    """
    
    def __init__(self, backup_file: str = "data/sessions_backup.json"):
        self.backup_file = Path(backup_file)
        self.sessions: Dict[str, Dict[str, Any]] = {}
        self.load_all()

    def load_all(self) -> None:
        """Loads sessions from the backup file."""
        if self.backup_file.exists():
            try:
                with open(self.backup_file, "r", encoding="utf-8") as f:
                    self.sessions = json.load(f)
                    logger.info(f"Loaded {len(self.sessions)} sessions from {self.backup_file}")
            except Exception as e:
                logger.error(f"Error loading sessions: {e}")

    def save_all(self) -> None:
        """Persists all sessions to the backup file."""
        try:
            with open(self.backup_file, "w", encoding="utf-8") as f:
                json.dump(self.sessions, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Error saving sessions: {e}")

    def get_by_id(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Retrieves a session by ID."""
        return self.sessions.get(session_id)

    def save(self, session_id: str, session_data: Dict[str, Any]) -> None:
        """Creates or updates a session."""
        self.sessions[session_id] = session_data
        self.save_all()

    def list_all(self) -> List[Dict[str, Any]]:
        """Returns a summary list of all sessions."""
        return [
            {
                "session_id": sid,
                "topic": s.get("protocol", {}).get("research_topic", ""),
                "papers_count": len(s.get("papers", [])),
                "documents_count": len(s.get("documents", [])),
                "step": s.get("step", "unknown")
            }
            for sid, s in self.sessions.items()
        ]

    def find_by_topic(self, topic: str) -> Optional[str]:
        """Finds an existing session ID for a given topic."""
        for sid, s in self.sessions.items():
            if s.get("protocol") and s["protocol"].get("research_topic") == topic:
                return sid
        return None

    def delete(self, session_id: str) -> bool:
        """Deletes a session."""
        if session_id in self.sessions:
            del self.sessions[session_id]
            self.save_all()
            return True
        return False

# Global instance
session_repo = SessionRepository()
