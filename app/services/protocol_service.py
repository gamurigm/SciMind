import uuid
from typing import List, Optional, Tuple, Any, Dict
from app.core.interfaces import ISessionRepository
from app.schemas import SLRProtocol, ResearchQuestion, PRISMAMatrix

class ProtocolService:
    """
    Service for managing SLR protocols and selection criteria.
    """
    def __init__(self, session_repo: ISessionRepository):
        self.repo = session_repo

    async def create_protocol(
        self,
        research_topic: str, 
        initial_questions: List[str], 
        research_title: str = "",
        authors: List[str] = [],
        date_range: Optional[List[int]] = None
    ) -> Tuple[str, SLRProtocol, str]:
        
        existing_sid = self.repo.find_by_topic(research_topic)
        if existing_sid:
            session = self.repo.get_by_id(existing_sid)
            return existing_sid, SLRProtocol(**session["protocol"]), "loaded_from_cache"

        session_id = f"slr_{uuid.uuid4().hex[:8]}"
        
        questions = [
            ResearchQuestion(
                id=f"RQ{i+1}",
                question=q,
                question_type="primary" if i == 0 else "secondary"
            )
            for i, q in enumerate(initial_questions)
        ]
        
        protocol = SLRProtocol(
            research_topic=research_topic,
            research_title=research_title or f"SLR: {research_topic}",
            research_questions=questions,
            date_range=tuple(date_range) if date_range else (2020, 2025)
        )
        
        session_data = {
            "protocol": protocol.model_dump(),
            "papers": [],
            "prisma": PRISMAMatrix().model_dump(),
            "step": "protocol_definition",
            "logs": ["Sesión iniciada.", "Protocolo de investigación creado."],
            "progress": 5
        }
        
        self.repo.save(session_id, session_data)
        return session_id, protocol, "created"

    def update_criteria(
        self,
        session_id: str, 
        inclusion: Optional[List[dict]] = None,
        exclusion: Optional[List[dict]] = None,
        quality: Optional[List[dict]] = None
    ) -> bool:
        session = self.repo.get_by_id(session_id)
        if not session: return False
        
        protocol = session["protocol"]
        if inclusion is not None: protocol["criteria"]["inclusion"] = inclusion
        if exclusion is not None: protocol["criteria"]["exclusion"] = exclusion
        if quality is not None: protocol["quality_criteria"]["criteria"] = quality
            
        session["protocol"] = protocol
        session["step"] = "criteria_defined"
        self.repo.save(session_id, session)
        return True
