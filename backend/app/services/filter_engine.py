"""Filter Engine service for excluding recruiters and validating practice types."""
from sqlalchemy.orm import Session
from typing import Dict, Any, List
import re
import logging
from app.models import PracticeType

logger = logging.getLogger(__name__)


class FilterEngine:
    """Service for filtering job postings to exclude recruiters and validate practice types."""
    
    # Recruiter indicator keywords
    RECRUITER_KEYWORDS = [
        "recruiter",
        "recruiting firm",
        "staffing agency",
        "headhunter",
        "talent acquisition",
        "we place",
        "we specialize in placing",
        "multiple clients",
        "nationwide opportunities",
        "submit resume",
        "apply now",
        "staffing company",
        "recruitment agency"
    ]
    
    # Practice type keywords
    PRIVATE_PRACTICE_KEYWORDS = [
        "private practice",
        "independent practice",
        "family-owned",
        "physician-owned",
        "locally owned",
        "community clinic",
        "independent clinic"
    ]
    
    PE_FUNDED_KEYWORDS = [
        "private equity",
        "backed by",
        "portfolio company",
        "recent acquisition",
        "multi-state",
        "rapid expansion",
        "growth capital",
        "pe-backed",
        "private equity backed"
    ]
    
    PHYSICIAN_OWNED_KEYWORDS = [
        "physician-owned",
        "doctor-owned",
        "founded by dr",
        "owner-operator",
        "practice owner",
        "physician owner"
    ]
    
    def __init__(self, db: Session):
        self.db = db
    
    def is_valid_lead(self, posting: Dict[str, Any], filters: Dict[str, Any]) -> bool:
        """
        Check if a posting is a valid lead based on filters.
        
        Returns True if:
        - Not a recruiter posting (if excludeRecruiters is True)
        - Matches practice type filters
        """
        raw_text = posting.get("raw_text", "").lower()
        practice_name = posting.get("practice_name", "").lower()
        combined_text = f"{raw_text} {practice_name}"
        
        # Check recruiter exclusion
        if filters.get("excludeRecruiters", True):
            if self._is_recruiter(combined_text):
                logger.debug(f"Filtered out recruiter: {posting.get('practice_name')}")
                return False
        
        # Check practice type
        practice_types = filters.get("practiceTypes", [])
        if practice_types:
            posting_practice_type = self._detect_practice_type(combined_text)
            if posting_practice_type and posting_practice_type.value not in practice_types:
                logger.debug(f"Filtered out wrong practice type: {posting.get('practice_name')}")
                return False
        
        return True
    
    def _is_recruiter(self, text: str) -> bool:
        """Check if text indicates a recruiter/staffing agency."""
        text_lower = text.lower()
        for keyword in self.RECRUITER_KEYWORDS:
            if keyword.lower() in text_lower:
                return True
        return False
    
    def _detect_practice_type(self, text: str) -> PracticeType | None:
        """Detect practice type from text."""
        text_lower = text.lower()
        
        # Check PE-funded first (most specific)
        for keyword in self.PE_FUNDED_KEYWORDS:
            if keyword.lower() in text_lower:
                return PracticeType.PE_FUNDED
        
        # Check physician-owned
        for keyword in self.PHYSICIAN_OWNED_KEYWORDS:
            if keyword.lower() in text_lower:
                return PracticeType.PHYSICIAN_OWNED
        
        # Check private practice
        for keyword in self.PRIVATE_PRACTICE_KEYWORDS:
            if keyword.lower() in text_lower:
                return PracticeType.PRIVATE
        
        # Default to private if no specific indicators
        return PracticeType.PRIVATE

