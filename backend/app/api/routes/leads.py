"""Leads API routes."""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_
from uuid import UUID
from typing import Optional, List
from app.database import get_db
from app.schemas import LeadResponse, LeadListResponse
from app.models import Lead, PracticeType, LeadStatus

router = APIRouter()


@router.get("/leads", response_model=LeadListResponse)
async def list_leads(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: Optional[LeadStatus] = None,
    practice_type: Optional[PracticeType] = None,
    location_state: Optional[str] = None,
    min_score: Optional[int] = Query(None, ge=0, le=100),
    max_score: Optional[int] = Query(None, ge=0, le=100),
    db: Session = Depends(get_db)
):
    """
    List leads with filtering and pagination.
    
    Supports filtering by status, practice type, location, and score range.
    """
    query = db.query(Lead)
    
    # Apply filters
    if status:
        query = query.filter(Lead.status == status)
    if practice_type:
        query = query.filter(Lead.practice_type == practice_type)
    if location_state:
        query = query.filter(Lead.location_state == location_state)
    if min_score is not None:
        query = query.filter(Lead.urgency_score >= min_score)
    if max_score is not None:
        query = query.filter(Lead.urgency_score <= max_score)
    
    # Get total count
    total = query.count()
    
    # Apply pagination
    offset = (page - 1) * page_size
    leads = query.order_by(Lead.urgency_score.desc(), Lead.discovered_at.desc()).offset(offset).limit(page_size).all()
    
    # Calculate pages
    pages = (total + page_size - 1) // page_size
    
    return LeadListResponse(
        items=[LeadResponse.model_validate(lead) for lead in leads],
        total=total,
        page=page,
        page_size=page_size,
        pages=pages
    )


@router.get("/leads/{lead_id}", response_model=LeadResponse)
async def get_lead(lead_id: UUID, db: Session = Depends(get_db)):
    """Get lead details including contacts."""
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    
    return LeadResponse.model_validate(lead)

