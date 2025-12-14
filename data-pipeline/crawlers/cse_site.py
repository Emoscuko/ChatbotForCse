"""
CSE Department Announcements Crawler
Scrapes actual announcements from CSE department website.
"""

import logging
import requests
from bs4 import BeautifulSoup
import urllib3

# Disable SSL warnings
# University websites often use self-signed or expired certificates. 
# This prevents the console from being flooded with security warnings.
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Set up the logger for this module
logger = logging.getLogger(__name__)

class CseSiteCrawler:
    """
    Crawler specifically designed for the Akdeniz University CSE department announcements page.
    """
    def __init__(self):
        self.base_url = "https://cse.akdeniz.edu.tr"
        self.list_url = "https://cse.akdeniz.edu.tr/tr/duyurular"
        # Using a User-Agent header makes the script look like a standard web browser (Chrome/Windows).
        # This helps prevent the server from blocking the request as a "bot".
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }

    def fetch_links(self):
        """
        Scrapes the list page for announcement titles and URLs.
        
        Returns: 
            List[Dict]: A list of dictionaries, e.g., [{'title': 'Exam Schedule', 'link': 'https://...'}]
        """
        logger.info(f"📡 Connecting to {self.list_url}...")
        
        try:
            # verify=False skips SSL certificate verification (necessary for some edu sites).
            # timeout=15 ensures the script doesn't hang indefinitely if the server is down.
            response = requests.get(self.list_url, headers=self.headers, verify=False, timeout=15)
            
            # Check if the request was successful (Status Code 200). Raises an error otherwise.
            response.raise_for_status()
            
            # Parse the raw HTML content
            soup = BeautifulSoup(response.content, "html.parser")
            
            results = []
            
            # --- PARSING LOGIC ---
            # Based on the website structure, announcements are wrapped in a div with class 'list-announcement'.
            list_group = soup.find("div", class_="list-announcement")
            
            # Safety check: if the website layout changed, stop here to avoid crashing.
            if not list_group:
                logger.warning("⚠️ Could not find 'div.list-announcement'. Website structure might have changed.")
                return []

            # Find all anchor tags (<a>) that act as list items.
            items = list_group.find_all("a", class_="list-group-item")
            
            for item in items:
                # 1. Extract Title: get_text strips HTML tags and whitespace.
                title = item.get_text(strip=True)
                
                # 2. Extract Link: Get the 'href' attribute.
                relative_link = item.get('href')
                
                # specific validation to ensure we have data
                if not title or not relative_link:
                    continue

                # 3. Handle relative URLs:
                # If the link is "/announcement/123", we need to prepend the base URL.
                # If it's already "http://...", we leave it alone.
                if not relative_link.startswith("http"):
                    full_link = self.base_url + relative_link
                else:
                    full_link = relative_link
                
                results.append({
                    "title": title,
                    "link": full_link
                })
                
            logger.info(f"✅ Successfully found {len(results)} announcements.")
            return results

        except Exception as e:
            logger.error(f"❌ Error fetching links: {e}")
            return []