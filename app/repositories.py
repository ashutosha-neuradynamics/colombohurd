from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import List, Optional, Dict, Any
from app.models import (
    Case, ConversationMessage, ToolCallLog, IntakeAnswer,
    Document, Booking, HandoffEvent, CaseStatus, VisaBucket
)
import uuid


class CaseRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def create_case(self, session_id: Optional[str] = None) -> Case:
        if not session_id:
            session_id = str(uuid.uuid4())
        case = Case(session_id=session_id)
        self.db.add(case)
        self.db.commit()
        self.db.refresh(case)
        return case
    
    def get_case_by_session_id(self, session_id: str) -> Optional[Case]:
        return self.db.query(Case).filter(Case.session_id == session_id).first()
    
    def update_case_status(self, case_id: int, status: CaseStatus, visa_bucket: Optional[VisaBucket] = None) -> Case:
        case = self.db.query(Case).filter(Case.id == case_id).first()
        if case:
            case.status = status
            if visa_bucket:
                case.visa_bucket = visa_bucket
            self.db.commit()
            self.db.refresh(case)
        return case


class ConversationRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def add_message(self, case_id: int, role: str, content: str) -> ConversationMessage:
        message = ConversationMessage(case_id=case_id, role=role, content=content)
        self.db.add(message)
        self.db.commit()
        self.db.refresh(message)
        return message
    
    def get_messages(self, case_id: int, limit: Optional[int] = None) -> List[ConversationMessage]:
        query = self.db.query(ConversationMessage).filter(ConversationMessage.case_id == case_id).order_by(ConversationMessage.created_at)
        if limit:
            query = query.limit(limit)
        return query.all()


class IntakeRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def save_answer(self, case_id: int, section: str, field: str, value: Any) -> IntakeAnswer:
        existing = self.db.query(IntakeAnswer).filter(
            and_(
                IntakeAnswer.case_id == case_id,
                IntakeAnswer.section == section,
                IntakeAnswer.field == field
            )
        ).first()
        
        if existing:
            existing.value = value
            self.db.commit()
            self.db.refresh(existing)
            return existing
        else:
            answer = IntakeAnswer(case_id=case_id, section=section, field=field, value=value)
            self.db.add(answer)
            self.db.commit()
            self.db.refresh(answer)
            return answer
    
    def get_answers(self, case_id: int, section: Optional[str] = None) -> List[IntakeAnswer]:
        query = self.db.query(IntakeAnswer).filter(IntakeAnswer.case_id == case_id)
        if section:
            query = query.filter(IntakeAnswer.section == section)
        return query.all()
    
    def get_answer_dict(self, case_id: int) -> Dict[str, Dict[str, Any]]:
        answers = self.get_answers(case_id)
        result = {}
        for answer in answers:
            if answer.section not in result:
                result[answer.section] = {}
            result[answer.section][answer.field] = answer.value
        return result


class DocumentRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def create_document(self, case_id: int, filename: str, content_type: str, 
                       file_size: int, file_path: str, category: Optional[str] = None,
                       checksum: Optional[str] = None) -> Document:
        doc = Document(
            case_id=case_id,
            filename=filename,
            content_type=content_type,
            file_size=file_size,
            file_path=file_path,
            category=category,
            checksum=checksum
        )
        self.db.add(doc)
        self.db.commit()
        self.db.refresh(doc)
        return doc
    
    def get_documents(self, case_id: int) -> List[Document]:
        return self.db.query(Document).filter(Document.case_id == case_id).all()


class BookingRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def create_booking(self, case_id: int, scheduled_time: Any, timezone: str,
                      calendar_event_id: Optional[str] = None) -> Booking:
        booking = Booking(
            case_id=case_id,
            scheduled_time=scheduled_time,
            timezone=timezone,
            calendar_event_id=calendar_event_id
        )
        self.db.add(booking)
        self.db.commit()
        self.db.refresh(booking)
        return booking


class ToolCallRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def log_tool_call(self, case_id: int, tool_name: str, tool_input: Optional[Dict] = None,
                     tool_output: Optional[Dict] = None) -> ToolCallLog:
        log = ToolCallLog(
            case_id=case_id,
            tool_name=tool_name,
            tool_input=tool_input,
            tool_output=tool_output
        )
        self.db.add(log)
        self.db.commit()
        self.db.refresh(log)
        return log


class HandoffRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def create_handoff(self, case_id: int, reason: str, summary: Optional[str] = None) -> HandoffEvent:
        handoff = HandoffEvent(case_id=case_id, reason=reason, summary=summary)
        self.db.add(handoff)
        self.db.commit()
        self.db.refresh(handoff)
        return handoff

