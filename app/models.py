from sqlalchemy import Column, String, Integer, DateTime, Text, JSON, ForeignKey, Enum as SQLEnum, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
import enum
from app.database import Base


class VisaBucket(str, enum.Enum):
    EB2_NIW = "EB-2 NIW"
    EB1A = "EB-1A"
    E2 = "E-2"
    L1 = "L-1"
    FAMILY = "Family"
    OTHER = "Other"


class CaseStatus(str, enum.Enum):
    TRIAGE = "triage"
    INTAKE = "intake"
    DOCUMENTS = "documents"
    SCHEDULED = "scheduled"
    HANDOFF = "handoff"
    COMPLETE = "complete"


class Case(Base):
    __tablename__ = "cases"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, unique=True, index=True, nullable=False)
    visa_bucket = Column(SQLEnum(VisaBucket), nullable=True)
    status = Column(SQLEnum(CaseStatus), default=CaseStatus.TRIAGE, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    conversation_messages = relationship("ConversationMessage", back_populates="case")
    intake_answers = relationship("IntakeAnswer", back_populates="case")
    documents = relationship("Document", back_populates="case")
    bookings = relationship("Booking", back_populates="case")
    tool_calls = relationship("ToolCallLog", back_populates="case")


class ConversationMessage(Base):
    __tablename__ = "conversation_messages"
    
    id = Column(Integer, primary_key=True, index=True)
    case_id = Column(Integer, ForeignKey("cases.id"), nullable=False)
    role = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    case = relationship("Case", back_populates="conversation_messages")


class ToolCallLog(Base):
    __tablename__ = "tool_calls"
    
    id = Column(Integer, primary_key=True, index=True)
    case_id = Column(Integer, ForeignKey("cases.id"), nullable=False)
    tool_name = Column(String, nullable=False)
    tool_input = Column(JSON, nullable=True)
    tool_output = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    case = relationship("Case", back_populates="tool_calls")


class IntakeAnswer(Base):
    __tablename__ = "intake_answers"
    
    id = Column(Integer, primary_key=True, index=True)
    case_id = Column(Integer, ForeignKey("cases.id"), nullable=False)
    section = Column(String, nullable=False)
    field = Column(String, nullable=False)
    value = Column(JSON, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    case = relationship("Case", back_populates="intake_answers")


class Document(Base):
    __tablename__ = "documents"
    
    id = Column(Integer, primary_key=True, index=True)
    case_id = Column(Integer, ForeignKey("cases.id"), nullable=False)
    filename = Column(String, nullable=False)
    content_type = Column(String, nullable=False)
    file_size = Column(Integer, nullable=False)
    file_path = Column(String, nullable=False)
    category = Column(String, nullable=True)
    checksum = Column(String, nullable=True)
    uploaded_at = Column(DateTime(timezone=True), server_default=func.now())
    
    case = relationship("Case", back_populates="documents")


class Booking(Base):
    __tablename__ = "bookings"
    
    id = Column(Integer, primary_key=True, index=True)
    case_id = Column(Integer, ForeignKey("cases.id"), nullable=False)
    calendar_event_id = Column(String, nullable=True)
    scheduled_time = Column(DateTime(timezone=True), nullable=False)
    timezone = Column(String, nullable=False)
    confirmation_sent = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    case = relationship("Case", back_populates="bookings")


class HandoffEvent(Base):
    __tablename__ = "handoff_events"
    
    id = Column(Integer, primary_key=True, index=True)
    case_id = Column(Integer, ForeignKey("cases.id"), nullable=False)
    reason = Column(String, nullable=False)
    summary = Column(Text, nullable=True)
    notification_sent = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    case = relationship("Case", foreign_keys=[case_id])

