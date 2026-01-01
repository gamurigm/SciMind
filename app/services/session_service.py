from typing import Dict, Any, Optional, List
import logging
from app.core.interfaces import ISessionRepository

logger = logging.getLogger("scimind.services.session")

class SessionService:
    """
    Service for managing research session state and lifecycle.
    """
    def __init__(self, session_repo: ISessionRepository):
        self.repo = session_repo

    def get_session(self, session_id: str) -> Dict[str, Any]:
        session = self.repo.get_by_id(session_id)
        if not session:
            raise ValueError("Session not found")
        return session

    def update_session(self, session_id: str, updates: Dict[str, Any]) -> None:
        session = self.get_session(session_id)
        session.update(updates)
        self.repo.save(session_id, session)

    def list_sessions(self) -> List[Dict[str, Any]]:
        return self.repo.list_all()

    def delete_session(self, session_id: str) -> bool:
        return self.repo.delete(session_id)
