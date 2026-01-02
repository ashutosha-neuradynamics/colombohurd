from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.repositories import CaseRepository, HandoffRepository, IntakeRepository
from app.models import Case, CaseStatus
from app.services.notification_service import NotificationService
from app.services.intake_service import IntakeService
from app.config import settings

router = APIRouter(prefix="/api/cases", tags=["handoff"])


@router.post("/{case_id}/handoff")
async def trigger_handoff(
    case_id: int,
    reason: str = "intake_complete",
    db: Session = Depends(get_db)
):
    case = db.query(Case).filter(Case.id == case_id).first()
    
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    
    intake_repo = IntakeRepository(db)
    intake_service = IntakeService(intake_repo)
    
    answers = intake_repo.get_answer_dict(case_id)
    
    summary_parts = [
        f"Case ID: {case_id}",
        f"Visa Type: {case.visa_bucket.value if case.visa_bucket else 'Not determined'}",
        f"Status: {case.status.value}",
    ]
    
    if case.visa_bucket:
        completeness = intake_service.calculate_completeness(case_id, case.visa_bucket)
        summary_parts.append(f"Intake Completeness: {completeness.completeness_score:.0%}")
    
    if answers:
        summary_parts.append("\nIntake Summary:")
        for section, fields in answers.items():
            summary_parts.append(f"\n{section}:")
            for field, value in fields.items():
                summary_parts.append(f"  {field}: {value}")
    
    summary = "\n".join(summary_parts)
    
    handoff_repo = HandoffRepository(db)
    handoff = handoff_repo.create_handoff(case_id, reason, summary)
    
    notification_service = NotificationService()
    
    internal_emails = getattr(settings, "internal_notification_emails", ["admin@colombohurdlaw.com"])
    notification_service.send_handoff_notification(internal_emails, case_id, summary)
    
    case_repo = CaseRepository(db)
    case_repo.update_case_status(case_id, CaseStatus.HANDOFF)
    
    return {
        "handoff_id": handoff.id,
        "case_id": case_id,
        "reason": reason,
        "summary": summary,
        "notifications_sent": True
    }

