"""Celery background tasks."""
from celery import Task
from sqlalchemy.orm import Session
from uuid import UUID
from app.celery_app import celery_app
from app.database import SessionLocal
from app.models import Search, Lead
from app.services.search_agent import SearchAgent
from app.services.filter_engine import FilterEngine
from app.services.ranking import RankingService
from app.services.contact_extractor import ContactExtractor
from app.services.email_service import EmailService
from app.schemas import SearchRequest
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


def get_db_session():
    """Get database session for tasks."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@celery_app.task(bind=True, name="app.tasks.run_search_task")
def run_search_task(self: Task, search_id: UUID, search_request: SearchRequest):
    """
    Background task to run a complete search workflow:
    1. Search for job postings
    2. Filter out recruiters
    3. Rank leads
    4. Extract contacts
    """
    db = next(get_db_session())
    try:
        search = db.query(Search).filter(Search.id == search_id).first()
        if not search:
            logger.error(f"Search {search_id} not found")
            return
        
        logger.info(f"Starting search task for search {search_id}")
        
        # Step 1: Search Agent - Find job postings
        search_agent = SearchAgent(db=db)
        raw_postings = search_agent.search(
            keywords=search_request.keywords,
            locations=search_request.filters.get("locations", ["nationwide"])
        )
        logger.info(f"Found {len(raw_postings)} raw job postings")
        
        # Step 2: Filter Engine - Remove recruiters and validate practice types
        filter_engine = FilterEngine(db=db)
        filtered_leads = []
        for posting in raw_postings:
            if filter_engine.is_valid_lead(posting, search_request.filters):
                filtered_leads.append(posting)
        logger.info(f"Filtered to {len(filtered_leads)} valid leads")
        
        # Step 3: Ranking - Score and rank leads
        ranking_service = RankingService(db=db)
        ranked_leads = ranking_service.rank_leads(filtered_leads)
        logger.info(f"Ranked {len(ranked_leads)} leads")
        
        # Step 4: Create Lead records in database
        leads_created = 0
        for lead_data in ranked_leads[:100]:  # Top 100 leads
            lead = Lead(
                practice_name=lead_data.get("practice_name", "Unknown"),
                practice_type=lead_data.get("practice_type"),
                location_city=lead_data.get("location_city"),
                location_state=lead_data.get("location_state"),
                role_title=lead_data.get("role_title"),
                job_posting_url=lead_data.get("job_posting_url"),
                urgency_score=lead_data.get("urgency_score", 0),
                compensation_range=lead_data.get("compensation_range"),
                hiring_signals=lead_data.get("hiring_signals", {}),
                discovered_at=datetime.utcnow(),
                status=LeadStatus.NEW
            )
            db.add(lead)
            leads_created += 1
        
        db.commit()
        
        # Step 5: Contact Extraction (async, can be done separately)
        # This can be triggered separately or run here
        contact_extractor = ContactExtractor(db=db)
        for lead in db.query(Lead).filter(Lead.id.in_([l.id for l in db.query(Lead).limit(10)])):
            contact_extractor.extract_contacts(lead.id)
        
        # Update search record
        search.leads_found = leads_created
        search.completed_at = datetime.utcnow()
        db.commit()
        
        logger.info(f"Search {search_id} completed. Created {leads_created} leads")
        
    except Exception as e:
        logger.error(f"Error in search task {search_id}: {str(e)}", exc_info=True)
        if search:
            search.completed_at = datetime.utcnow()
            db.commit()
        raise
    finally:
        db.close()


@celery_app.task(bind=True, name="app.tasks.send_email_task")
def send_email_task(self: Task, email_id: UUID):
    """Background task to send an email."""
    db = next(get_db_session())
    try:
        from app.models import Email
        
        email = db.query(Email).filter(Email.id == email_id).first()
        if not email:
            logger.error(f"Email {email_id} not found")
            return
        
        email_service = EmailService(db=db)
        email_service.send_email(email_id)
        
        logger.info(f"Email {email_id} sent successfully")
        
    except Exception as e:
        logger.error(f"Error sending email {email_id}: {str(e)}", exc_info=True)
        raise
    finally:
        db.close()

