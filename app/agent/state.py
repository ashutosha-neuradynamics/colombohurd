from typing import TypedDict, List, Optional, Dict, Any
from app.models import VisaBucket, CaseStatus
from app.schemas.intake import UserProfile


class AgentState(TypedDict):
    session_id: str
    case_id: Optional[int]
    messages: List[Dict[str, str]]
    user_profile: Optional[UserProfile]
    visa_bucket: Optional[VisaBucket]
    case_status: CaseStatus
    intake_progress: Dict[str, Any]
    tool_calls: List[Dict[str, Any]]
    handoff_triggered: bool

