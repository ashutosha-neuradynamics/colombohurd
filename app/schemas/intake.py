from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import date
from app.models import VisaBucket


class PersonalInfo(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    date_of_birth: Optional[date] = None
    country_of_birth: Optional[str] = None
    current_country: Optional[str] = None
    citizenship: Optional[str] = None


class Education(BaseModel):
    degree: Optional[str] = None
    field_of_study: Optional[str] = None
    institution: Optional[str] = None
    graduation_year: Optional[int] = None
    country: Optional[str] = None


class WorkExperience(BaseModel):
    position: Optional[str] = None
    employer: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    country: Optional[str] = None
    description: Optional[str] = None


class Publication(BaseModel):
    title: Optional[str] = None
    journal_or_venue: Optional[str] = None
    year: Optional[int] = None
    authors: Optional[List[str]] = None
    citation_count: Optional[int] = None


class Award(BaseModel):
    title: Optional[str] = None
    organization: Optional[str] = None
    year: Optional[int] = None
    description: Optional[str] = None


class Membership(BaseModel):
    organization: Optional[str] = None
    role: Optional[str] = None
    start_date: Optional[date] = None


class EB2NIWIntake(BaseModel):
    personal_info: PersonalInfo = Field(default_factory=PersonalInfo)
    education: List[Education] = Field(default_factory=list)
    work_experience: List[WorkExperience] = Field(default_factory=list)
    publications: List[Publication] = Field(default_factory=list)
    awards: List[Award] = Field(default_factory=list)
    memberships: List[Membership] = Field(default_factory=list)
    research_contributions: Optional[str] = None
    proposed_endeavor: Optional[str] = None
    national_interest_statement: Optional[str] = None
    u_s_immigration_history: Optional[Dict[str, Any]] = None
    dependents: Optional[List[Dict[str, Any]]] = None


class EB1AIntake(BaseModel):
    personal_info: PersonalInfo = Field(default_factory=PersonalInfo)
    education: List[Education] = Field(default_factory=list)
    work_experience: List[WorkExperience] = Field(default_factory=list)
    publications: List[Publication] = Field(default_factory=list)
    awards: List[Award] = Field(default_factory=list)
    memberships: List[Membership] = Field(default_factory=list)
    media_coverage: Optional[List[Dict[str, Any]]] = None
    judging_experience: Optional[List[Dict[str, Any]]] = None
    original_contributions: Optional[str] = None
    scholarly_articles: Optional[List[Dict[str, Any]]] = None
    critical_role: Optional[str] = None
    high_salary: Optional[float] = None
    commercial_success: Optional[str] = None
    u_s_immigration_history: Optional[Dict[str, Any]] = None
    dependents: Optional[List[Dict[str, Any]]] = None


class UserProfile(BaseModel):
    profession: Optional[str] = None
    current_location: Optional[str] = None
    objective: Optional[str] = None
    timeline: Optional[str] = None
    has_resume: bool = False


class IntakeCompleteness(BaseModel):
    completeness_score: float = Field(ge=0.0, le=1.0)
    missing_fields: List[str] = Field(default_factory=list)
    next_question: Optional[str] = None
    section: Optional[str] = None

