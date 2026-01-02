from typing import List, Dict, Any
from app.schemas.intake import UserProfile
from app.models import VisaBucket


class VisaClassifierService:
    def get_visa_recommendation(self, user_profile: UserProfile) -> List[Dict[str, Any]]:
        recommendations = []
        
        if not user_profile.profession or not user_profile.objective:
            return recommendations
        
        profession_lower = user_profile.profession.lower()
        objective_lower = user_profile.objective.lower()
        
        eb2_niw_score = 0
        eb1a_score = 0
        
        if any(keyword in profession_lower for keyword in ["researcher", "scientist", "engineer", "doctor", "professor", "phd"]):
            eb2_niw_score += 3
            eb1a_score += 2
        
        if any(keyword in objective_lower for keyword in ["work", "employment", "job", "research"]):
            eb2_niw_score += 2
            eb1a_score += 1
        
        if any(keyword in profession_lower for keyword in ["researcher", "scientist", "professor"]):
            eb1a_score += 2
        
        if eb2_niw_score > 0:
            recommendations.append({
                "visa_bucket": VisaBucket.EB2_NIW,
                "confidence": min(0.9, 0.5 + (eb2_niw_score * 0.1)),
                "reason": "Based on your profession and objectives, EB-2 NIW (National Interest Waiver) may be suitable for individuals with advanced degrees or exceptional ability.",
                "next_questions": ["What is your highest level of education?", "Do you have publications or research contributions?"]
            })
        
        if eb1a_score > 0:
            recommendations.append({
                "visa_bucket": VisaBucket.EB1A,
                "confidence": min(0.9, 0.4 + (eb1a_score * 0.1)),
                "reason": "EB-1A (Extraordinary Ability) may be suitable if you have demonstrated extraordinary ability in sciences, arts, education, business, or athletics.",
                "next_questions": ["Do you have significant awards or recognition?", "Have you published extensively in your field?"]
            })
        
        recommendations.sort(key=lambda x: x["confidence"], reverse=True)
        return recommendations[:2]

