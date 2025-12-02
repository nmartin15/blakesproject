"""Analytics API routes."""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, case
from datetime import datetime, timedelta
from typing import Optional
from app.database import get_db
from app.schemas import AnalyticsSummaryResponse, AnalyticsResponse
from app.models import Lead, Email, Analytics, PracticeType, LeadStatus

router = APIRouter()


@router.get("/analytics", response_model=AnalyticsSummaryResponse)
async def get_analytics(
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    db: Session = Depends(get_db)
):
    """
    Get analytics summary with performance metrics.
    
    Returns aggregated statistics including leads discovered, emails sent,
    open rates, response rates, and breakdowns by practice type and status.
    """
    # Default to last 30 days if no date range provided
    if not end_date:
        end_date = datetime.utcnow()
    if not start_date:
        start_date = end_date - timedelta(days=30)
    
    # Total leads
    total_leads = db.query(Lead).count()
    
    # Total emails sent
    total_emails_sent = db.query(Email).filter(Email.sent_at.isnot(None)).count()
    
    # Calculate open rate
    emails_opened = db.query(Email).filter(Email.opened_at.isnot(None)).count()
    open_rate = (emails_opened / total_emails_sent * 100) if total_emails_sent > 0 else 0.0
    
    # Calculate response rate
    emails_responded = db.query(Email).filter(Email.responded_at.isnot(None)).count()
    response_rate = (emails_responded / total_emails_sent * 100) if total_emails_sent > 0 else 0.0
    
    # Calculate conversion rate (leads that became clients)
    # For now, we'll use a placeholder - conversions tracking can be added later
    conversions = 0
    conversion_rate = 0.0
    
    # Leads by practice type
    leads_by_practice_type = {}
    for practice_type in PracticeType:
        count = db.query(Lead).filter(Lead.practice_type == practice_type).count()
        leads_by_practice_type[practice_type.value] = count
    
    # Leads by status
    leads_by_status = {}
    for status in LeadStatus:
        count = db.query(Lead).filter(Lead.status == status).count()
        leads_by_status[status.value] = count
    
    # Recent analytics (daily aggregates)
    recent_analytics = []
    current_date = start_date.date()
    end_date_only = end_date.date()
    
    while current_date <= end_date_only:
        date_start = datetime.combine(current_date, datetime.min.time())
        date_end = datetime.combine(current_date, datetime.max.time())
        
        leads_count = db.query(Lead).filter(
            Lead.discovered_at >= date_start,
            Lead.discovered_at <= date_end
        ).count()
        
        emails_count = db.query(Email).filter(
            Email.sent_at >= date_start,
            Email.sent_at <= date_end
        ).count()
        
        if leads_count > 0 or emails_count > 0:
            recent_analytics.append(
                AnalyticsResponse(
                    date=date_start,
                    searches_run=0,  # TODO: Track searches separately
                    leads_discovered=leads_count,
                    emails_sent=emails_count,
                    open_rate=None,
                    response_rate=None,
                    conversions=0
                )
            )
        
        current_date += timedelta(days=1)
    
    return AnalyticsSummaryResponse(
        total_leads=total_leads,
        total_emails_sent=total_emails_sent,
        open_rate=round(open_rate, 2),
        response_rate=round(response_rate, 2),
        conversion_rate=round(conversion_rate, 2),
        leads_by_practice_type=leads_by_practice_type,
        leads_by_status=leads_by_status,
        recent_analytics=recent_analytics
    )

