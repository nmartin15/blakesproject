"""Search API routes."""
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from uuid import UUID
from app.database import get_db
from app.schemas import SearchRequest, SearchResponse
from app.models import Search
from app.tasks import run_search_task
from datetime import datetime

router = APIRouter()


@router.post("/search", response_model=SearchResponse, status_code=201)
async def create_search(
    search_request: SearchRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Start a new lead discovery search.
    
    This endpoint creates a search job and runs it asynchronously in the background.
    """
    # Create search record
    search = Search(
        keywords=search_request.keywords,
        filters=search_request.filters,
        started_at=datetime.utcnow(),
        created_by="system"  # TODO: Add user authentication
    )
    db.add(search)
    db.commit()
    db.refresh(search)
    
    # Start background task
    background_tasks.add_task(run_search_task, search.id, search_request)
    
    return SearchResponse(
        id=search.id,
        keywords=search.keywords,
        filters=search.filters,
        started_at=search.started_at,
        status="running"
    )


@router.get("/search/{search_id}", response_model=SearchResponse)
async def get_search(search_id: UUID, db: Session = Depends(get_db)):
    """Get search status and details."""
    search = db.query(Search).filter(Search.id == search_id).first()
    if not search:
        raise HTTPException(status_code=404, detail="Search not found")
    
    status = "completed" if search.completed_at else "running"
    
    return SearchResponse(
        id=search.id,
        keywords=search.keywords,
        filters=search.filters,
        started_at=search.started_at,
        status=status
    )

