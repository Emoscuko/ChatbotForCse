import logging
import requests
from bs4 import BeautifulSoup
import urllib3

# Disable SSL warnings for the university site (SKS subdomain)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

logger = logging.getLogger(__name__)

class DiningCrawler:
    """
    Crawler designed to fetch the weekly food menu image from the SKS (Health, Culture, Sports) website.
    """
    def __init__(self):
        # The specific URL where the weekly menu is hosted
        self.menu_page_url = "https://sks.akdeniz.edu.tr/tr/haftalik_yemek_listesi-6391"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }

    def fetch_menu_image(self) -> bytes:
        """
        Scrapes the SKS page, locates the menu image inside the main article text, 
        and downloads the image data.

        Returns:
            bytes: The raw binary data of the image (can be saved to a file or sent via bot).
            None: If extraction fails.
        """
        logger.info(f"🍽️  Connecting to {self.menu_page_url}...")
        
        try:
            # Request the HTML page containing the menu
            response = requests.get(self.menu_page_url, headers=self.headers, verify=False, timeout=15)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, "html.parser")
            
            # --- SELECTOR LOGIC ---
            # The content on SKS pages is usually contained within a div called 'article-text'.
            article_text = soup.find("div", class_="article-text")
            
            if not article_text:
                logger.warning("⚠️  Could not find 'article-text' div.")
                return None

            # Find the first <img> tag inside the article text.
            # Assumption: The first image in the article is the menu.
            img_tag = article_text.find("img")
            
            if not img_tag:
                logger.warning("⚠️  No image found inside article-text.")
                return None

            # Get the source URL of the image
            img_src = img_tag.get('src')
            
            # Handle relative URLs (e.g., "/images/menu.jpg" -> "https://sks.../images/menu.jpg")
            if not img_src.startswith("http"):
                base = "https://sks.akdeniz.edu.tr"
                # Ensure we don't end up with double slashes like "https://site//image.jpg"
                if not img_src.startswith("/"):
                    img_src = f"{base}/{img_src}"
                else:
                    img_src = f"{base}{img_src}"

            logger.info(f"📸 Found Menu Image URL: {img_src}")
            
            # --- IMAGE DOWNLOAD ---
            # Perform a second HTTP request to download the actual image file
            img_response = requests.get(img_src, headers=self.headers, verify=False, timeout=15)
            
            # Return the binary content (response.content) so it can be handled by the caller
            return img_response.content

        except Exception as e:
            logger.error(f"❌ Dining Scraper Error: {e}")
            return None