from typing import List, Dict, Any
from app.models import VisaBucket
from app.schemas.intake import UserProfile


class DocumentChecklistService:
    def generate_checklist(self, visa_bucket: VisaBucket, user_profile: UserProfile) -> List[Dict[str, Any]]:
        base_documents = [
            {"category": "identity", "document": "Passport (all pages)", "required": True},
            {"category": "identity", "document": "Birth certificate", "required": True},
            {"category": "identity", "document": "Marriage certificate (if applicable)", "required": False},
        ]
        
        if visa_bucket == VisaBucket.EB2_NIW:
            return base_documents + [
                {"category": "education", "document": "Diplomas and transcripts", "required": True},
                {"category": "education", "document": "Degree certificates", "required": True},
                {"category": "professional", "document": "Curriculum Vitae (CV)", "required": True},
                {"category": "professional", "document": "Letters of recommendation", "required": True},
                {"category": "professional", "document": "Employment letters", "required": False},
                {"category": "research", "document": "Publications list", "required": False},
                {"category": "research", "document": "Research papers", "required": False},
                {"category": "research", "document": "Citations evidence", "required": False},
                {"category": "awards", "document": "Awards and honors certificates", "required": False},
                {"category": "membership", "document": "Professional memberships", "required": False},
            ]
        
        elif visa_bucket == VisaBucket.EB1A:
            return base_documents + [
                {"category": "education", "document": "Diplomas and transcripts", "required": True},
                {"category": "education", "document": "Degree certificates", "required": True},
                {"category": "professional", "document": "Curriculum Vitae (CV)", "required": True},
                {"category": "professional", "document": "Letters of recommendation (at least 3)", "required": True},
                {"category": "awards", "document": "Awards and honors certificates", "required": False},
                {"category": "awards", "document": "Evidence of major awards", "required": False},
                {"category": "publications", "document": "Publications list", "required": False},
                {"category": "publications", "document": "Published articles", "required": False},
                {"category": "publications", "document": "Citations evidence", "required": False},
                {"category": "membership", "document": "Professional memberships", "required": False},
                {"category": "media", "document": "Media coverage", "required": False},
                {"category": "judging", "document": "Judging experience evidence", "required": False},
                {"category": "commercial", "document": "Commercial success evidence", "required": False},
            ]
        
        return base_documents

