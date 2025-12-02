"""Email Service for sending outreach emails."""
from typing import Dict
from sqlalchemy.orm import Session
from uuid import UUID
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import logging
from app.models import Email, Lead, Contact, DeliveryStatus
from app.config import settings
from datetime import datetime

logger = logging.getLogger(__name__)


class EmailService:
    """Service for sending personalized outreach emails."""
    
    EMAIL_TEMPLATE = """Hi {name},

I saw your posting for a {role}. I run a nationwide recruiting firm focused on PAs and NPs for 20+ years, helping private practices and physician‑owners quickly connect with qualified candidates.

If you'd like to discuss how we can support your hiring, I'd be glad to connect.

Best,
Blake
{phone} | {email}
"""
    
    EMAIL_SUBJECT = "Support for Your PA/NP Hiring"
    
    def __init__(self, db: Session):
        self.db = db
    
    def send_email(self, email_id: UUID) -> bool:
        """Send an email via SMTP."""
        email = self.db.query(Email).filter(Email.id == email_id).first()
        if not email:
            logger.error(f"Email {email_id} not found")
            return False
        
        lead = self.db.query(Lead).filter(Lead.id == email.lead_id).first()
        contact = self.db.query(Contact).filter(Contact.id == email.contact_id).first()
        
        if not lead or not contact:
            logger.error(f"Lead or contact not found for email {email_id}")
            return False
        
        if not contact.email:
            logger.error(f"Contact {contact.id} has no email address")
            return False
        
        try:
            # Create email message
            msg = MIMEMultipart("alternative")
            msg["Subject"] = email.subject
            msg["From"] = settings.FROM_EMAIL
            msg["To"] = contact.email
            
            # Use email body as-is (already personalized)
            personalized_body = email.body
            
            # Add text part
            text_part = MIMEText(personalized_body, "plain")
            msg.attach(text_part)
            
            # Send via SMTP
            with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
                server.starttls()
                server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
                server.send_message(msg)
            
            # Update email status
            email.delivery_status = DeliveryStatus.DELIVERED
            email.sent_at = datetime.utcnow()
            self.db.commit()
            
            logger.info(f"Email {email_id} sent successfully to {contact.email}")
            return True
        
        except Exception as e:
            logger.error(f"Error sending email {email_id}: {str(e)}")
            email.delivery_status = DeliveryStatus.FAILED
            self.db.commit()
            return False
    
    def generate_email_preview(self, lead_id: UUID, contact_id: UUID) -> Dict[str, str]:
        """Generate email preview for a lead and contact."""
        lead = self.db.query(Lead).filter(Lead.id == lead_id).first()
        contact = self.db.query(Contact).filter(Contact.id == contact_id).first()
        
        if not lead or not contact:
            return {"subject": "", "body": ""}
        
        # Personalize template
        body = self.EMAIL_TEMPLATE.format(
            name=contact.name or "there",
            role=lead.role_title or "PA/NP position",
            phone="[Phone]",  # TODO: Add Blake's phone
            email=settings.FROM_EMAIL
        )
        
        return {
            "subject": self.EMAIL_SUBJECT,
            "body": body
        }

