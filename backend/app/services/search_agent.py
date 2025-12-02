"""Search Agent service for discovering job postings."""
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
from bs4 import BeautifulSoup
import time
import logging
from app.config import settings

logger = logging.getLogger(__name__)


class SearchAgent:
    """Service for searching job boards and extracting postings."""
    
    def __init__(self, db: Session):
        self.db = db
        self.delay = settings.REQUEST_DELAY_SECONDS
    
    def search(self, keywords: List[str], locations: List[str]) -> List[Dict[str, Any]]:
        """
        Search job boards for PA/NP positions.
        
        Uses free scraping (no paid APIs) to find job postings.
        """
        all_postings = []
        
        # Search Indeed (free scraping)
        indeed_postings = self._search_indeed(keywords, locations)
        all_postings.extend(indeed_postings)
        
        # Search ZipRecruiter (free scraping)
        ziprecruiter_postings = self._search_ziprecruiter(keywords, locations)
        all_postings.extend(ziprecruiter_postings)
        
        # Search LinkedIn Jobs (free scraping)
        linkedin_postings = self._search_linkedin(keywords, locations)
        all_postings.extend(linkedin_postings)
        
        logger.info(f"Total postings found: {len(all_postings)}")
        return all_postings
    
    def _search_indeed(self, keywords: List[str], locations: List[str]) -> List[Dict[str, Any]]:
        """Search Indeed using Playwright."""
        postings = []
        
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()
                
                for keyword in keywords:
                    for location in locations:
                        # Build Indeed search URL
                        if location.lower() == "nationwide":
                            url = f"https://www.indeed.com/jobs?q={keyword.replace(' ', '+')}"
                        else:
                            url = f"https://www.indeed.com/jobs?q={keyword.replace(' ', '+')}&l={location.replace(' ', '+')}"
                        
                        try:
                            page.goto(url, wait_until="networkidle", timeout=30000)
                            time.sleep(self.delay)
                            
                            # Extract job postings from page
                            soup = BeautifulSoup(page.content(), "html.parser")
                            job_cards = soup.find_all("div", class_="job_seen_beacon")
                            
                            for card in job_cards[:25]:  # Limit to first 25 per search
                                posting = self._parse_indeed_posting(card, keyword)
                                if posting:
                                    postings.append(posting)
                            
                        except PlaywrightTimeoutError:
                            logger.warning(f"Timeout searching Indeed for {keyword} in {location}")
                        except Exception as e:
                            logger.error(f"Error searching Indeed: {str(e)}")
                
                browser.close()
        
        except Exception as e:
            logger.error(f"Error in Indeed search: {str(e)}")
        
        return postings
    
    def _parse_indeed_posting(self, card, keyword: str) -> Dict[str, Any] | None:
        """Parse an Indeed job posting card."""
        try:
            title_elem = card.find("h2", class_="jobTitle")
            company_elem = card.find("span", {"data-testid": "company-name"})
            location_elem = card.find("div", {"data-testid": "text-location"})
            link_elem = card.find("a", class_="jcs-JobTitle")
            
            if not title_elem or not company_elem:
                return None
            
            title = title_elem.get_text(strip=True)
            company = company_elem.get_text(strip=True)
            location = location_elem.get_text(strip=True) if location_elem else "Unknown"
            link = f"https://www.indeed.com{link_elem['href']}" if link_elem else None
            
            return {
                "practice_name": company,
                "role_title": title,
                "location": location,
                "job_posting_url": link,
                "source": "indeed",
                "keywords": [keyword],
                "raw_text": card.get_text()
            }
        except Exception as e:
            logger.error(f"Error parsing Indeed posting: {str(e)}")
            return None
    
    def _search_ziprecruiter(self, keywords: List[str], locations: List[str]) -> List[Dict[str, Any]]:
        """Search ZipRecruiter using Playwright."""
        postings = []
        
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()
                
                for keyword in keywords:
                    for location in locations:
                        if location.lower() == "nationwide":
                            url = f"https://www.ziprecruiter.com/jobs-search?search={keyword.replace(' ', '+')}"
                        else:
                            url = f"https://www.ziprecruiter.com/jobs-search?search={keyword.replace(' ', '+')}&location={location.replace(' ', '+')}"
                        
                        try:
                            page.goto(url, wait_until="networkidle", timeout=30000)
                            time.sleep(self.delay)
                            
                            soup = BeautifulSoup(page.content(), "html.parser")
                            job_cards = soup.find_all("article", class_="job_result")
                            
                            for card in job_cards[:25]:
                                posting = self._parse_ziprecruiter_posting(card, keyword)
                                if posting:
                                    postings.append(posting)
                        
                        except Exception as e:
                            logger.error(f"Error searching ZipRecruiter: {str(e)}")
                
                browser.close()
        
        except Exception as e:
            logger.error(f"Error in ZipRecruiter search: {str(e)}")
        
        return postings
    
    def _parse_ziprecruiter_posting(self, card, keyword: str) -> Dict[str, Any] | None:
        """Parse a ZipRecruiter job posting card."""
        try:
            title_elem = card.find("h2", class_="job_title")
            company_elem = card.find("a", class_="company_name")
            location_elem = card.find("div", class_="location")
            link_elem = card.find("a", class_="job_link")
            
            if not title_elem:
                return None
            
            title = title_elem.get_text(strip=True)
            company = company_elem.get_text(strip=True) if company_elem else "Unknown"
            location = location_elem.get_text(strip=True) if location_elem else "Unknown"
            link = link_elem["href"] if link_elem else None
            
            return {
                "practice_name": company,
                "role_title": title,
                "location": location,
                "job_posting_url": link,
                "source": "ziprecruiter",
                "keywords": [keyword],
                "raw_text": card.get_text()
            }
        except Exception as e:
            logger.error(f"Error parsing ZipRecruiter posting: {str(e)}")
            return None
    
    def _search_linkedin(self, keywords: List[str], locations: List[str]) -> List[Dict[str, Any]]:
        """Search LinkedIn Jobs using Playwright."""
        postings = []
        
        # LinkedIn requires authentication, so this is a placeholder
        # In production, you'd need to handle LinkedIn login
        logger.info("LinkedIn search requires authentication - skipping for now")
        
        return postings

