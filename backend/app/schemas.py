"""Pydantic schemas for API request/response validation."""
from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from uuid import UUID
from app.models import PracticeType, LeadStatus, DeliveryStatus, ContactSource


# Search Schemas
class SearchRequest(BaseModel):
    """Request schema for starting a new search."""
    keywords: List[str] = Field(..., description="Search keywords (e.g., ['Physician Assistant', 'Nurse Practitioner'])")
    locations: List[str] = Field(default=["nationwide"], description="Location filters")
    filters: Dict[str, Any] = Field(
        default_factory=lambda: {
            "excludeRecruiters": True,
            "practiceTypes": ["private", "pe_funded", "physician_owned"]
        },
        description="Search filters"
    )


class SearchResponse(BaseModel):
    """Response schema for search creation."""
    id: UUID
    keywords: List[str]
    filters: Dict[str, Any]
    started_at: datetime
    status: str
    
    class Config:
        from_attributes = True


# Lead Schemas
class ContactBase(BaseModel):
    """Base contact schema."""
    name: str
    title: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    linkedin_url: Optional[str] = None
    verified: bool = False
    source: Optional[ContactSource] = None


class ContactCreate(ContactBase):
    """Schema for creating a contact."""
    lead_id: UUID


class ContactResponse(ContactBase):
    """Response schema for contact."""
    id: UUID
    lead_id: UUID
    created_at: datetime
    
    class Config:
        from_attributes = True
        use_enum_values = True


class LeadBase(BaseModel):
    """Base lead schema."""
    practice_name: str
    practice_type: PracticeType
    location_city: Optional[str] = None
    location_state: Optional[str] = None
    role_title: Optional[str] = None
    job_posting_url: Optional[str] = None
    urgency_score: int = Field(default=0, ge=0, le=100)
    compensation_range: Optional[str] = None
    hiring_signals: Optional[Dict[str, Any]] = None


class LeadCreate(LeadBase):
    """Schema for creating a lead."""
    pass


class LeadResponse(LeadBase):
    """Response schema for lead."""
    id: UUID
    status: LeadStatus
    discovered_at: datetime
    created_at: datetime
    updated_at: datetime
    contacts: List[ContactResponse] = []
    
    class Config:
        from_attributes = True
        use_enum_values = True


class LeadListResponse(BaseModel):
    """Response schema for lead list with pagination."""
    items: List[LeadResponse]
    total: int
    page: int
    page_size: int
    pages: int


# Email Schemas
class EmailCreate(BaseModel):
    """Schema for creating/sending an email."""
    lead_id: UUID
    contact_id: UUID
    subject: str
    body: str


class EmailResponse(BaseModel):
    """Response schema for email."""
    id: UUID
    lead_id: UUID
    contact_id: UUID
    subject: str
    body: str
    sent_at: Optional[datetime] = None
    opened_at: Optional[datetime] = None
    clicked_at: Optional[datetime] = None
    responded_at: Optional[datetime] = None
    delivery_status: Optional[DeliveryStatus] = None
    created_at: datetime
    
    class Config:
        from_attributes = True
        use_enum_values = True


# Approval Schemas
class ApprovalRequest(BaseModel):
    """Schema for approving a lead."""
    notes: Optional[str] = None


class SkipRequest(BaseModel):
    """Schema for skipping a lead."""
    reason: Optional[str] = None


# Analytics Schemas
class AnalyticsRequest(BaseModel):
    """Request schema for analytics with date range."""
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None


class AnalyticsResponse(BaseModel):
    """Response schema for analytics."""
    date: datetime
    searches_run: int
    leads_discovered: int
    emails_sent: int
    open_rate: Optional[float] = None
    response_rate: Optional[float] = None
    conversions: int
    
    class Config:
        from_attributes = True


class AnalyticsSummaryResponse(BaseModel):
    """Summary analytics response."""
    total_leads: int
    total_emails_sent: int
    open_rate: float
    response_rate: float
    conversion_rate: float
    leads_by_practice_type: Dict[str, int]
    leads_by_status: Dict[str, int]
    recent_analytics: List[AnalyticsResponse]

