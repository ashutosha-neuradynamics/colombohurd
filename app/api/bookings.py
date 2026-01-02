from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import datetime
from typing import Optional

from app.database import get_db
from app.repositories import CaseRepository, BookingRepository
from app.models import Case
from app.services.calendar_service import GoogleCalendarService
from app.config import settings

router = APIRouter(prefix="/api/cases", tags=["bookings"])


class BookingRequest(BaseModel):
    scheduled_time: datetime
    timezone: str
    attendee_email: Optional[str] = None


@router.post("/{case_id}/bookings")
async def create_booking(
    case_id: int,
    booking_request: BookingRequest,
    db: Session = Depends(get_db)
):
    case = db.query(Case).filter(Case.id == case_id).first()
    
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    
    calendar_service = GoogleCalendarService()
    
    if not settings.google_calendar_client_id or not settings.google_calendar_client_secret:
        booking_repo = BookingRepository(db)
        booking = booking_repo.create_booking(
            case_id=case_id,
            scheduled_time=booking_request.scheduled_time,
            timezone=booking_request.timezone
        )
        return {
            "id": booking.id,
            "scheduled_time": booking.scheduled_time.isoformat(),
            "timezone": booking.timezone,
            "message": "Booking created (calendar integration not configured)"
        }
    
    try:
        end_time = booking_request.scheduled_time.replace(
            hour=booking_request.scheduled_time.hour + 1
        )
        
        event = calendar_service.create_event(
            summary=f"Consultation - Case {case_id}",
            start_time=booking_request.scheduled_time,
            end_time=end_time,
            timezone=booking_request.timezone,
            description=f"Immigration consultation for case {case_id}",
            attendee_email=booking_request.attendee_email
        )
        
        booking_repo = BookingRepository(db)
        booking = booking_repo.create_booking(
            case_id=case_id,
            scheduled_time=booking_request.scheduled_time,
            timezone=booking_request.timezone,
            calendar_event_id=event['id']
        )
        
        return {
            "id": booking.id,
            "scheduled_time": booking.scheduled_time.isoformat(),
            "timezone": booking.timezone,
            "calendar_event_id": event['id'],
            "calendar_link": event.get('htmlLink')
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create calendar event: {str(e)}")


@router.get("/{case_id}/bookings")
async def get_bookings(
    case_id: int,
    db: Session = Depends(get_db)
):
    case = db.query(Case).filter(Case.id == case_id).first()
    
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    
    booking_repo = BookingRepository(db)
    bookings = case.bookings
    
    return [
        {
            "id": booking.id,
            "scheduled_time": booking.scheduled_time.isoformat(),
            "timezone": booking.timezone,
            "calendar_event_id": booking.calendar_event_id,
            "confirmation_sent": booking.confirmation_sent
        }
        for booking in bookings
    ]

