from typing import Optional, List, Dict, Any
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from app.config import settings


class NotificationService:
    def __init__(self):
        self.smtp_server = "smtp.gmail.com"
        self.smtp_port = 587
        self.sender_email = None
        self.sender_password = None
    
    def send_email(
        self,
        to_email: str,
        subject: str,
        body: str,
        html_body: Optional[str] = None
    ) -> bool:
        if not self.sender_email or not self.sender_password:
            print(f"[Email not configured] Would send to {to_email}: {subject}")
            return False
        
        try:
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = self.sender_email
            msg['To'] = to_email
            
            msg.attach(MIMEText(body, 'plain'))
            if html_body:
                msg.attach(MIMEText(html_body, 'html'))
            
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.send_message(msg)
            
            return True
        except Exception as e:
            print(f"Failed to send email: {e}")
            return False
    
    def send_intake_started_notification(self, user_email: str, case_id: int):
        subject = "Intake Process Started - Colombo & Hurd Law"
        body = f"""
Dear Client,

Thank you for starting the intake process with Colombo & Hurd Law.

Your case ID is: {case_id}

We will guide you through the process step by step. If you have any questions, please don't hesitate to reach out.

Best regards,
Colombo & Hurd Law Team
"""
        return self.send_email(user_email, subject, body)
    
    def send_consultation_booked_notification(
        self,
        user_email: str,
        case_id: int,
        scheduled_time: str,
        calendar_link: Optional[str] = None
    ):
        subject = "Consultation Scheduled - Colombo & Hurd Law"
        body = f"""
Dear Client,

Your consultation has been scheduled.

Case ID: {case_id}
Scheduled Time: {scheduled_time}
"""
        if calendar_link:
            body += f"\nCalendar Link: {calendar_link}"
        
        body += """

We look forward to speaking with you.

Best regards,
Colombo & Hurd Law Team
"""
        return self.send_email(user_email, subject, body)
    
    def send_handoff_notification(
        self,
        internal_emails: List[str],
        case_id: int,
        summary: str
    ):
        subject = f"Case {case_id} Ready for Attorney Review"
        body = f"""
A new case is ready for attorney review.

Case ID: {case_id}

Summary:
{summary}

Please review the case in the system.

Best regards,
Intake System
"""
        
        results = []
        for email in internal_emails:
            results.append(self.send_email(email, subject, body))
        
        return all(results)
    
    def send_document_request_notification(
        self,
        user_email: str,
        case_id: int,
        checklist: List[Dict[str, Any]]
    ):
        subject = "Document Checklist - Colombo & Hurd Law"
        
        required_docs = [doc for doc in checklist if doc.get("required")]
        optional_docs = [doc for doc in checklist if not doc.get("required")]
        
        body = f"""
Dear Client,

Please upload the following documents for your case (ID: {case_id}).

Required Documents:
"""
        for doc in required_docs:
            body += f"- {doc['document']}\n"
        
        if optional_docs:
            body += "\nOptional Documents:\n"
            for doc in optional_docs:
                body += f"- {doc['document']}\n"
        
        body += """

You can upload documents through the chat interface.

Best regards,
Colombo & Hurd Law Team
"""
        return self.send_email(user_email, subject, body)

