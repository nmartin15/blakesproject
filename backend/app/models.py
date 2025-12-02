"""SQLAlchemy models for Blake Recruiting Platform."""
from sqlalchemy import Column, String, Integer, Boolean, Text, DateTime, ForeignKey, Enum as SQLEnum, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
import enum

from app.database import Base


class PracticeType(str, enum.Enum):
    """Practice type enumeration."""
    PRIVATE = "private"
    PE_FUNDED = "pe_funded"
    PHYSICIAN_OWNED = "physician_owned"


class LeadStatus(str, enum.Enum):
    """Lead status enumeration."""
    NEW = "new"
    REVIEWED = "reviewed"
    APPROVED = "approved"
    SKIPPED = "skipped"
    CONTACTED = "contacted"


class DeliveryStatus(str, enum.Enum):
    """Email delivery status enumeration."""
    SENT = "sent"
    DELIVERED = "delivered"
    BOUNCED = "bounced"
    FAILED = "failed"


class ContactSource(str, enum.Enum):
    """Contact source enumeration."""
    WEBSITE = "website"
    LINKEDIN = "linkedin"
    HUNTER = "hunter"
    CLEARBIT = "clearbit"


class Lead(Base):
    """Lead model representing a discovered hiring opportunity."""
    __tablename__ = "leads"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    practice_name = Column(String(255), nullable=False)
    practice_type = Column(SQLEnum(PracticeType), nullable=False)
    location_city = Column(String(100))
    location_state = Column(String(50))
    role_title = Column(String(255))
    job_posting_url = Column(Text)
    urgency_score = Column(Integer, default=0)  # 0-100
    compensation_range = Column(String(100))
    hiring_signals = Column(JSONB)  # Stores urgency keywords, volume signals, PE indicators
    discovered_at = Column(DateTime, default=datetime.utcnow)
    status = Column(SQLEnum(LeadStatus), default=LeadStatus.NEW)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    contacts = relationship("Contact", back_populates="lead", cascade="all, delete-orphan")
    emails = relationship("Email", back_populates="lead", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Lead(id={self.id}, practice={self.practice_name}, status={self.status})>"


class Contact(Base):
    """Contact model representing a decision maker at a practice."""
    __tablename__ = "contacts"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    lead_id = Column(UUID(as_uuid=True), ForeignKey("leads.id"), nullable=False)
    name = Column(String(255), nullable=False)
    title = Column(String(255))
    email = Column(String(255))
    phone = Column(String(50))
    linkedin_url = Column(Text)
    verified = Column(Boolean, default=False)
    source = Column(SQLEnum(ContactSource))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    lead = relationship("Lead", back_populates="contacts")
    emails = relationship("Email", back_populates="contact")
    
    def __repr__(self):
        return f"<Contact(id={self.id}, name={self.name}, email={self.email})>"


class Email(Base):
    """Email model representing sent outreach emails."""
    __tablename__ = "emails"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    lead_id = Column(UUID(as_uuid=True), ForeignKey("leads.id"), nullable=False)
    contact_id = Column(UUID(as_uuid=True), ForeignKey("contacts.id"), nullable=False)
    subject = Column(Text, nullable=False)
    body = Column(Text, nullable=False)
    sent_at = Column(DateTime)
    opened_at = Column(DateTime)
    clicked_at = Column(DateTime)
    responded_at = Column(DateTime)
    delivery_status = Column(SQLEnum(DeliveryStatus))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    lead = relationship("Lead", back_populates="emails")
    contact = relationship("Contact", back_populates="emails")
    
    def __repr__(self):
        return f"<Email(id={self.id}, lead_id={self.lead_id}, status={self.delivery_status})>"


class Search(Base):
    """Search model representing a lead discovery search job."""
    __tablename__ = "searches"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    keywords = Column(JSONB)  # Array of search terms
    filters = Column(JSONB)  # excludeRecruiters, practiceTypes, locations
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime)
    leads_found = Column(Integer, default=0)
    leads_approved = Column(Integer, default=0)
    created_by = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<Search(id={self.id}, keywords={self.keywords}, leads_found={self.leads_found})>"


class Analytics(Base):
    """Analytics model for tracking performance metrics."""
    __tablename__ = "analytics"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    date = Column(DateTime, nullable=False)
    searches_run = Column(Integer, default=0)
    leads_discovered = Column(Integer, default=0)
    emails_sent = Column(Integer, default=0)
    open_rate = Column(Integer)  # Percentage
    response_rate = Column(Integer)  # Percentage
    conversions = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<Analytics(id={self.id}, date={self.date}, leads={self.leads_discovered})>"

