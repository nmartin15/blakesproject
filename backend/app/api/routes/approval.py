"""Approval API routes."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from uuid import UUID
from app.database import get_db
from app.schemas import ApprovalRequest, SkipRequest, LeadResponse
from app.models import Lead, LeadStatus

router = APIRouter()


@router.post("/leads/{lead_id}/approve", response_model=LeadResponse)
async def approve_lead(
    lead_id: UUID,
    approval_request: ApprovalRequest = None,
    db: Session = Depends(get_db)
):
    """Approve a lead for outreach."""
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    
    lead.status = LeadStatus.APPROVED
    db.commit()
    db.refresh(lead)
    
    return LeadResponse.model_validate(lead)


@router.post("/leads/{lead_id}/skip", response_model=LeadResponse)
async def skip_lead(
    lead_id: UUID,
    skip_request: SkipRequest = None,
    db: Session = Depends(get_db)
):
    """Skip a lead (mark as skipped)."""
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    
    lead.status = LeadStatus.SKIPPED
    db.commit()
    db.refresh(lead)
    
    return LeadResponse.model_validate(lead)

