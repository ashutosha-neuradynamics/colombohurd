from typing import Optional, Dict, Any
from datetime import datetime, timedelta
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from app.config import settings
import json


class GoogleCalendarService:
    def __init__(self):
        self.client_id = settings.google_calendar_client_id
        self.client_secret = settings.google_calendar_client_secret
        self.scopes = ['https://www.googleapis.com/auth/calendar']
        self.service = None
    
    def get_authorization_url(self, redirect_uri: str) -> str:
        flow = Flow.from_client_config(
            {
                "web": {
                    "client_id": self.client_id,
                    "client_secret": self.client_secret,
                    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                    "token_uri": "https://oauth2.googleapis.com/token",
                    "redirect_uris": [redirect_uri]
                }
            },
            scopes=self.scopes
        )
        flow.redirect_uri = redirect_uri
        authorization_url, _ = flow.authorization_url(
            access_type='offline',
            include_granted_scopes='true'
        )
        return authorization_url
    
    def get_credentials_from_code(self, code: str, redirect_uri: str) -> Credentials:
        flow = Flow.from_client_config(
            {
                "web": {
                    "client_id": self.client_id,
                    "client_secret": self.client_secret,
                    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                    "token_uri": "https://oauth2.googleapis.com/token",
                    "redirect_uris": [redirect_uri]
                }
            },
            scopes=self.scopes
        )
        flow.redirect_uri = redirect_uri
        flow.fetch_token(code=code)
        return flow.credentials
    
    def build_service(self, credentials: Credentials):
        self.service = build('calendar', 'v3', credentials=credentials)
    
    def create_event(
        self,
        summary: str,
        start_time: datetime,
        end_time: datetime,
        timezone: str,
        description: Optional[str] = None,
        attendee_email: Optional[str] = None
    ) -> Dict[str, Any]:
        if not self.service:
            raise ValueError("Calendar service not initialized. Call build_service first.")
        
        event = {
            'summary': summary,
            'start': {
                'dateTime': start_time.isoformat(),
                'timeZone': timezone,
            },
            'end': {
                'dateTime': end_time.isoformat(),
                'timeZone': timezone,
            },
        }
        
        if description:
            event['description'] = description
        
        if attendee_email:
            event['attendees'] = [{'email': attendee_email}]
        
        try:
            created_event = self.service.events().insert(
                calendarId='primary',
                body=event
            ).execute()
            
            return {
                'id': created_event.get('id'),
                'htmlLink': created_event.get('htmlLink'),
                'start': created_event.get('start'),
                'end': created_event.get('end'),
            }
        except HttpError as error:
            raise Exception(f"An error occurred: {error}")
    
    def get_available_slots(
        self,
        start_date: datetime,
        end_date: datetime,
        duration_minutes: int = 60
    ) -> list:
        if not self.service:
            raise ValueError("Calendar service not initialized. Call build_service first.")
        
        try:
            freebusy_request = {
                'timeMin': start_date.isoformat() + 'Z',
                'timeMax': end_date.isoformat() + 'Z',
                'items': [{'id': 'primary'}]
            }
            
            freebusy_response = self.service.freebusy().query(body=freebusy_request).execute()
            
            busy_periods = freebusy_response.get('calendars', {}).get('primary', {}).get('busy', [])
            
            available_slots = []
            current_time = start_date
            
            while current_time < end_date:
                slot_end = current_time + timedelta(minutes=duration_minutes)
                
                is_busy = False
                for busy in busy_periods:
                    busy_start = datetime.fromisoformat(busy['start'].replace('Z', '+00:00'))
                    busy_end = datetime.fromisoformat(busy['end'].replace('Z', '+00:00'))
                    
                    if (current_time < busy_end and slot_end > busy_start):
                        is_busy = True
                        break
                
                if not is_busy:
                    available_slots.append({
                        'start': current_time.isoformat(),
                        'end': slot_end.isoformat()
                    })
                
                current_time += timedelta(minutes=30)
            
            return available_slots
        except HttpError as error:
            raise Exception(f"An error occurred: {error}")

