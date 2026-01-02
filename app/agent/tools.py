from typing import Dict, Any, Optional
from langchain_core.tools import tool
from app.schemas.intake import UserProfile
from app.models import VisaBucket
from app.services.visa_classifier import VisaClassifierService
from app.services.intake_service import IntakeService
from app.services.document_checklist import DocumentChecklistService
from app.repositories import (
    CaseRepository, IntakeRepository, ConversationRepository,
    ToolCallRepository
)


class AgentTools:
    def __init__(
        self,
        case_repo: CaseRepository,
        intake_repo: IntakeRepository,
        conversation_repo: ConversationRepository,
        tool_call_repo: ToolCallRepository,
        visa_classifier: VisaClassifierService,
        intake_service: IntakeService,
        document_checklist_service: DocumentChecklistService,
    ):
        self.case_repo = case_repo
        self.intake_repo = intake_repo
        self.conversation_repo = conversation_repo
        self.tool_call_repo = tool_call_repo
        self.visa_classifier = visa_classifier
        self.intake_service = intake_service
        self.document_checklist_service = document_checklist_service
    
    def get_visa_recommendation_tool(self, user_profile: UserProfile) -> Dict[str, Any]:
        recommendations = self.visa_classifier.get_visa_recommendation(user_profile)
        return {
            "recommendations": recommendations,
            "message": "Based on your profile, here are potential visa options. Please note: This is informational only and not legal advice. An attorney will review your case."
        }
    
    def start_intake_tool(self, case_id: int, visa_bucket: VisaBucket) -> Dict[str, Any]:
        self.case_repo.update_case_status(case_id, CaseStatus.INTAKE, visa_bucket)
        return {
            "status": "intake_started",
            "visa_bucket": visa_bucket.value,
            "message": f"I'll help you complete the intake for {visa_bucket.value}. Let's start with some basic information."
        }
    
    def save_answer_tool(self, case_id: int, section: str, field: str, value: Any) -> Dict[str, Any]:
        self.intake_repo.save_answer(case_id, section, field, value)
        return {
            "status": "saved",
            "section": section,
            "field": field,
            "message": "Thank you, I've saved that information."
        }
    
    def get_next_question_tool(self, case_id: int, visa_bucket: VisaBucket) -> Optional[Dict[str, Any]]:
        return self.intake_service.get_next_question(case_id, visa_bucket)
    
    def generate_document_checklist_tool(self, case_id: int, visa_bucket: VisaBucket, user_profile: UserProfile) -> Dict[str, Any]:
        checklist = self.document_checklist_service.generate_checklist(visa_bucket, user_profile)
        return {
            "checklist": checklist,
            "message": "Here is your personalized document checklist. You can upload documents as we proceed."
        }
    
    def log_tool_call(self, case_id: int, tool_name: str, tool_input: Dict, tool_output: Dict):
        self.tool_call_repo.log_tool_call(case_id, tool_name, tool_input, tool_output)

