from typing import Dict, Any, Optional, List
from app.schemas.intake import (
    EB2NIWIntake, EB1AIntake, IntakeCompleteness, UserProfile
)
from app.models import VisaBucket
from app.repositories import IntakeRepository


class IntakeService:
    def __init__(self, intake_repo: IntakeRepository):
        self.intake_repo = intake_repo
    
    def get_intake_model(self, visa_bucket: VisaBucket) -> type:
        if visa_bucket == VisaBucket.EB2_NIW:
            return EB2NIWIntake
        elif visa_bucket == VisaBucket.EB1A:
            return EB1AIntake
        else:
            raise ValueError(f"Unsupported visa bucket: {visa_bucket}")
    
    def get_required_fields(self, visa_bucket: VisaBucket) -> Dict[str, List[str]]:
        if visa_bucket == VisaBucket.EB2_NIW:
            return {
                "personal_info": ["first_name", "last_name", "email", "country_of_birth"],
                "education": ["degree", "field_of_study", "institution"],
                "proposed_endeavor": ["proposed_endeavor"],
            }
        elif visa_bucket == VisaBucket.EB1A:
            return {
                "personal_info": ["first_name", "last_name", "email", "country_of_birth"],
                "education": ["degree", "field_of_study", "institution"],
                "original_contributions": ["original_contributions"],
            }
        return {}
    
    def calculate_completeness(self, case_id: int, visa_bucket: VisaBucket) -> IntakeCompleteness:
        answers = self.intake_repo.get_answer_dict(case_id)
        required_fields = self.get_required_fields(visa_bucket)
        
        total_required = 0
        filled_required = 0
        missing_fields = []
        
        for section, fields in required_fields.items():
            section_data = answers.get(section, {})
            for field in fields:
                total_required += 1
                if section_data.get(field) is not None:
                    filled_required += 1
                else:
                    missing_fields.append(f"{section}.{field}")
        
        completeness_score = filled_required / total_required if total_required > 0 else 0.0
        
        next_question = None
        next_section = None
        if missing_fields:
            first_missing = missing_fields[0]
            parts = first_missing.split(".", 1)
            if len(parts) == 2:
                next_section = parts[0]
                next_question = parts[1]
        
        return IntakeCompleteness(
            completeness_score=completeness_score,
            missing_fields=missing_fields,
            next_question=next_question,
            section=next_section
        )
    
    def get_next_question(self, case_id: int, visa_bucket: VisaBucket) -> Optional[Dict[str, str]]:
        completeness = self.calculate_completeness(case_id, visa_bucket)
        if completeness.next_question and completeness.section:
            return {
                "section": completeness.section,
                "field": completeness.next_question,
                "question": self._field_to_question(completeness.section, completeness.next_question)
            }
        return None
    
    def _field_to_question(self, section: str, field: str) -> str:
        questions = {
            "personal_info": {
                "first_name": "What is your first name?",
                "last_name": "What is your last name?",
                "email": "What is your email address?",
                "country_of_birth": "What is your country of birth?",
                "phone": "What is your phone number?",
                "date_of_birth": "What is your date of birth?",
                "current_country": "What country are you currently in?",
                "citizenship": "What is your citizenship?",
            },
            "education": {
                "degree": "What is your highest degree?",
                "field_of_study": "What is your field of study?",
                "institution": "Which institution did you attend?",
                "graduation_year": "What year did you graduate?",
            },
            "proposed_endeavor": {
                "proposed_endeavor": "Please describe your proposed endeavor in the United States.",
            },
            "original_contributions": {
                "original_contributions": "Please describe your original contributions to your field.",
            },
        }
        return questions.get(section, {}).get(field, f"Please provide {field}")

