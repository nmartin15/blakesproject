"""Email API routes."""
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from uuid import UUID
from app.database import get_db
from app.schemas import EmailCreate, EmailResponse
from app.models import Email, Lead, Contact, DeliveryStatus
from app.tasks import send_email_task
from datetime import datetime

router = APIRouter()


@router.post("/email/send", response_model=EmailResponse, status_code=201)
async def send_email(
    email_request: EmailCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Send an outreach email to an approved lead.
    
    The email is sent asynchronously via Celery task.
    """
    # Verify lead exists and is approved
    lead = db.query(Lead).filter(Lead.id == email_request.lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    
    if lead.status != LeadStatus.APPROVED:
        raise HTTPException(
            status_code=400,
            detail=f"Lead must be approved before sending email. Current status: {lead.status}"
        )
    
    # Verify contact exists
    contact = db.query(Contact).filter(Contact.id == email_request.contact_id).first()
    if not contact:
        raise HTTPException(status_code=404, detail="Contact not found")
    
    # Create email record
    email = Email(
        lead_id=email_request.lead_id,
        contact_id=email_request.contact_id,
        subject=email_request.subject,
        body=email_request.body,
        delivery_status=DeliveryStatus.SENT,
        sent_at=datetime.utcnow()
    )
    db.add(email)
    
    # Update lead status
    lead.status = LeadStatus.CONTACTED
    db.commit()
    db.refresh(email)
    
    # Send email asynchronously
    background_tasks.add_task(send_email_task, email.id)
    
    return EmailResponse.model_validate(email)


@router.get("/email/{email_id}", response_model=EmailResponse)
async def get_email(email_id: UUID, db: Session = Depends(get_db)):
    """Get email details and status."""
    email = db.query(Email).filter(Email.id == email_id).first()
    if not email:
        raise HTTPException(status_code=404, detail="Email not found")
    
    return EmailResponse.model_validate(email)

