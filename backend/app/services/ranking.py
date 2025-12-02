"""Ranking service for scoring leads by urgency, compensation, volume, and PE backing."""
from sqlalchemy.orm import Session
from typing import List, Dict, Any
import re
import logging
from app.models import PracticeType

logger = logging.getLogger(__name__)


class RankingService:
    """Service for ranking leads by hiring aggressiveness signals."""
    
    # Urgency keywords
    URGENCY_KEYWORDS = [
        "immediate",
        "urgent",
        "asap",
        "immediately",
        "right away",
        "fill quickly",
        "short notice",
        "start date soon",
        "expedited",
        "time-sensitive",
        "urgently",
        "as soon as possible"
    ]
    
    # Volume/expansion keywords
    VOLUME_KEYWORDS = [
        "multiple positions",
        "expanding",
        "growing",
        "new location",
        "opening",
        "hiring multiple",
        "several openings",
        "multiple openings"
    ]
    
    # PE/Growth keywords
    PE_KEYWORDS = [
        "private equity",
        "pe-backed",
        "rapid expansion",
        "multi-site",
        "multi-location",
        "growth capital",
        "scaling",
        "acquisition"
    ]
    
    # Sign-on bonus keywords
    BONUS_KEYWORDS = [
        "sign-on bonus",
        "signing bonus",
        "relocation bonus",
        "bonus",
        "sign on",
        "signing"
    ]
    
    def __init__(self, db: Session):
        self.db = db
    
    def rank_leads(self, leads: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Rank leads by scoring them based on hiring signals.
        
        Scoring:
        - Urgency: +20 points
        - Compensation above market: +15 points
        - Volume signals: +15 points
        - Sign-on bonus: +10 points
        - PE backing: +10 points
        
        Total score: 0-100
        """
        scored_leads = []
        
        for lead in leads:
            score = 0
            hiring_signals = {}
            
            raw_text = lead.get("raw_text", "").lower()
            practice_name = lead.get("practice_name", "").lower()
            combined_text = f"{raw_text} {practice_name}"
            
            # Urgency scoring (+20)
            urgency_score = self._score_urgency(combined_text)
            if urgency_score > 0:
                score += 20
                hiring_signals["urgency"] = True
            
            # Compensation scoring (+15)
            comp_score = self._score_compensation(combined_text)
            if comp_score > 0:
                score += 15
                hiring_signals["high_compensation"] = True
                lead["compensation_range"] = self._extract_compensation(combined_text)
            
            # Volume scoring (+15)
            volume_score = self._score_volume(combined_text)
            if volume_score > 0:
                score += 15
                hiring_signals["volume_signals"] = True
            
            # Sign-on bonus scoring (+10)
            bonus_score = self._score_bonus(combined_text)
            if bonus_score > 0:
                score += 10
                hiring_signals["sign_on_bonus"] = True
            
            # PE backing scoring (+10)
            pe_score = self._score_pe_backing(combined_text)
            if pe_score > 0:
                score += 10
                hiring_signals["pe_backing"] = True
                lead["practice_type"] = PracticeType.PE_FUNDED
            
            # Set practice type if not already set
            if "practice_type" not in lead:
                lead["practice_type"] = PracticeType.PRIVATE
            
            # Update lead with score and signals
            lead["urgency_score"] = min(score, 100)  # Cap at 100
            lead["hiring_signals"] = hiring_signals
            
            scored_leads.append(lead)
        
        # Sort by score descending
        scored_leads.sort(key=lambda x: x.get("urgency_score", 0), reverse=True)
        
        logger.info(f"Ranked {len(scored_leads)} leads")
        return scored_leads
    
    def _score_urgency(self, text: str) -> int:
        """Score urgency signals in text."""
        matches = sum(1 for keyword in self.URGENCY_KEYWORDS if keyword in text)
        return min(matches, 1)  # Return 1 if any urgency keyword found
    
    def _score_compensation(self, text: str) -> int:
        """Score compensation mentions (look for high compensation indicators)."""
        # Look for salary ranges
        salary_patterns = [
            r'\$(\d{2,3}),?\d{3}',  # $100,000 or $100000
            r'(\d{2,3})k',  # 100k
            r'(\d{2,3}),?\d{3}\s*-\s*(\d{2,3}),?\d{3}',  # Range
        ]
        
        for pattern in salary_patterns:
            matches = re.findall(pattern, text)
            if matches:
                # Check if salary is above $120k (above market for PA/NP)
                for match in matches:
                    if isinstance(match, tuple):
                        match = match[0]
                    try:
                        salary = int(match.replace(',', '').replace('k', '000'))
                        if salary >= 120000:
                            return 1
                    except ValueError:
                        continue
        
        # Check for high compensation keywords
        high_comp_keywords = ["competitive", "excellent compensation", "top pay", "above market"]
        if any(keyword in text for keyword in high_comp_keywords):
            return 1
        
        return 0
    
    def _extract_compensation(self, text: str) -> str:
        """Extract compensation range from text."""
        # Look for salary patterns
        salary_pattern = r'\$?(\d{2,3}),?\d{3}\s*-\s*\$?(\d{2,3}),?\d{3}'
        match = re.search(salary_pattern, text)
        if match:
            return f"${match.group(1)},{match.group(2)}"
        
        # Look for single salary
        single_pattern = r'\$(\d{2,3}),?\d{3}'
        match = re.search(single_pattern, text)
        if match:
            return f"${match.group(1)}"
        
        return "Not specified"
    
    def _score_volume(self, text: str) -> int:
        """Score volume/expansion signals."""
        matches = sum(1 for keyword in self.VOLUME_KEYWORDS if keyword in text)
        return min(matches, 1)
    
    def _score_bonus(self, text: str) -> int:
        """Score sign-on bonus mentions."""
        matches = sum(1 for keyword in self.BONUS_KEYWORDS if keyword in text)
        return min(matches, 1)
    
    def _score_pe_backing(self, text: str) -> int:
        """Score PE backing indicators."""
        matches = sum(1 for keyword in self.PE_KEYWORDS if keyword in text)
        return min(matches, 1)

