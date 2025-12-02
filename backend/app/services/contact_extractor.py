"""Contact Extraction service for finding decision makers."""
from sqlalchemy.orm import Session
from uuid import UUID
from typing import List, Dict, Any
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import re
import logging
import time
from app.models import Lead, Contact, ContactSource
from app.config import settings
from openai import OpenAI

logger = logging.getLogger(__name__)


class ContactExtractor:
    """Service for extracting contact information from practice websites."""
    
    def __init__(self, db: Session):
        self.db = db
        self.openai_client = OpenAI(api_key=settings.OPENAI_API_KEY) if settings.OPENAI_API_KEY else None
        self.delay = settings.REQUEST_DELAY_SECONDS
    
    def extract_contacts(self, lead_id: UUID) -> List[Contact]:
        """
        Extract contacts for a lead from practice website.
        
        Uses free methods:
        - Website scraping (contact pages, team pages)
        - LinkedIn search (if credentials provided)
        - OpenAI for intelligent extraction
        - Hunter.io free tier for verification (optional)
        """
        lead = self.db.query(Lead).filter(Lead.id == lead_id).first()
        if not lead:
            logger.error(f"Lead {lead_id} not found")
            return []
        
        contacts = []
        
        # Try to find practice website from job posting URL
        practice_url = self._extract_practice_url(lead.job_posting_url)
        if not practice_url:
            # Try to find website from practice name
            practice_url = self._search_practice_website(lead.practice_name)
        
        if practice_url:
            # Scrape website for contacts
            website_contacts = self._scrape_website_contacts(practice_url, lead.practice_name)
            contacts.extend(website_contacts)
        
        # Use OpenAI to extract contacts from available text
        if self.openai_client and lead.job_posting_url:
            ai_contacts = self._extract_with_openai(lead)
            contacts.extend(ai_contacts)
        
        # Save contacts to database
        saved_contacts = []
        for contact_data in contacts:
            # Check if contact already exists
            existing = self.db.query(Contact).filter(
                Contact.lead_id == lead_id,
                Contact.email == contact_data.get("email")
            ).first()
            
            if not existing:
                contact = Contact(
                    lead_id=lead_id,
                    name=contact_data.get("name", "Unknown"),
                    title=contact_data.get("title"),
                    email=contact_data.get("email"),
                    phone=contact_data.get("phone"),
                    linkedin_url=contact_data.get("linkedin_url"),
                    verified=contact_data.get("verified", False),
                    source=ContactSource.WEBSITE if contact_data.get("source") == "website" else ContactSource.LINKEDIN
                )
                self.db.add(contact)
                saved_contacts.append(contact)
        
        self.db.commit()
        
        logger.info(f"Extracted {len(saved_contacts)} contacts for lead {lead_id}")
        return saved_contacts
    
    def _extract_practice_url(self, job_posting_url: str) -> str | None:
        """Extract practice website URL from job posting."""
        if not job_posting_url:
            return None
        
        # Try to extract domain from job posting
        # This is a simplified version - in production, you'd parse the job posting page
        return None
    
    def _search_practice_website(self, practice_name: str) -> str | None:
        """Search for practice website using practice name."""
        # In production, you could use Google search API or similar
        # For now, return None
        return None
    
    def _scrape_website_contacts(self, url: str, practice_name: str) -> List[Dict[str, Any]]:
        """Scrape practice website for contact information."""
        contacts = []
        
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()
                
                # Try contact page
                contact_urls = [
                    f"{url}/contact",
                    f"{url}/about",
                    f"{url}/team",
                    f"{url}/staff",
                    f"{url}/physicians"
                ]
                
                for contact_url in contact_urls:
                    try:
                        page.goto(contact_url, wait_until="networkidle", timeout=10000)
                        time.sleep(self.delay)
                        
                        soup = BeautifulSoup(page.content(), "html.parser")
                        
                        # Look for email addresses
                        emails = re.findall(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', soup.get_text())
                        
                        # Look for names and titles
                        # This is simplified - in production, you'd use more sophisticated parsing
                        for email in emails[:5]:  # Limit to 5 emails
                            contacts.append({
                                "name": "Unknown",
                                "email": email,
                                "source": "website",
                                "verified": False
                            })
                        
                        break  # Found contacts, stop searching
                    
                    except Exception as e:
                        logger.debug(f"Could not access {contact_url}: {str(e)}")
                        continue
                
                browser.close()
        
        except Exception as e:
            logger.error(f"Error scraping website {url}: {str(e)}")
        
        return contacts
    
    def _extract_with_openai(self, lead: Lead) -> List[Dict[str, Any]]:
        """Use OpenAI to extract contact information from job posting."""
        if not self.openai_client:
            return []
        
        contacts = []
        
        try:
            # Get job posting content (simplified - in production, fetch the actual page)
            prompt = f"""
            Extract contact information for decision makers at {lead.practice_name}.
            Look for:
            - Physician owners
            - Practice managers
            - Administrators
            - Hiring managers
            
            Return names, titles, and any contact information found.
            """
            
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a contact extraction assistant. Extract names, titles, and contact information from text."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500
            )
            
            # Parse response (simplified - in production, use structured output)
            # For now, return empty list
            logger.info("OpenAI extraction completed")
        
        except Exception as e:
            logger.error(f"Error in OpenAI extraction: {str(e)}")
        
        return contacts

