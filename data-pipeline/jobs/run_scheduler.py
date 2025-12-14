"""
Main Scheduler Entry Point
Orchestrates the data pipeline: scraping -> processing -> database storage.
"""

import logging
import schedule
import time
import os
import sys
from dotenv import load_dotenv

# --- PATH SETUP ---
# Ensures Python can find modules in parent/sibling directories
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(parent_dir)

# --- IMPORTS ---
from crawlers.cse_site import CseSiteCrawler
from crawlers.dining import DiningCrawler
from services.llm_service import PipelineLLM
from storage.mongo_writer import get_mongo_writer

# Load environment variables (API keys, DB URIs) from .env file
load_dotenv()

# --- LOGGING SETUP ---
# Configures logging to print to console AND save to 'pipeline.log'
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('pipeline.log')
    ]
)
logger = logging.getLogger(__name__)

class DataPipeline:
    """
    Main data pipeline orchestrator.
    Responsible for initializing services and running scheduled synchronization jobs.
    """
    
    def __init__(self):
        try:
            # Initialize all sub-services
            self.db_writer = get_mongo_writer()    # Database Interface
            self.crawler = CseSiteCrawler()        # Announcement Scraper
            self.dining_crawler = DiningCrawler()  # Menu Image Scraper
            self.llm = PipelineLLM()               # AI Service
            
            # Default sync interval is 1800 seconds (30 mins) if not set in .env
            self.sync_interval = int(os.getenv('SYNC_INTERVAL', 1800)) 
            logger.info("✅ Pipeline tools initialized successfully.")
        except Exception as e:
            # Critical failure: If we can't connect to DB or init classes, the app shouldn't start.
            logger.critical(f"❌ Failed to init pipeline: {e}")
            sys.exit(1)

    def job_sync_menu(self):
        """
        Job to sync dining menu data.
        Flow: Fetch Image -> Send to Gemini -> Receive JSON -> Save to DB.
        """
        try:
            logger.info("🍽️  Starting DINING MENU sync job...")
            
            # Step 1: Download the raw image bytes from the university site
            image_bytes = self.dining_crawler.fetch_menu_image()
            
            if not image_bytes:
                logger.warning("⚠️  No menu image found.")
                return

            # Step 2: Use AI to "read" the image and convert it to structured JSON
            logger.info("🧠 Sending image to Gemini...")
            menu_json_list = self.llm.extract_menu_from_image(image_bytes)
            
            if not menu_json_list:
                logger.error("❌ LLM failed to extract JSON.")
                return
            
            logger.info(f"🔍 Gemini Response Data: {menu_json_list}")
            
            # Step 3: Save the structured data to MongoDB
            self.db_writer.save_menu_items(menu_json_list)
            
        except Exception as e:
            logger.error(f"❌ Error in menu sync job: {e}", exc_info=True)
    
    def job_sync_announcements(self):
        """
        Job to sync departmental announcements.
        Flow: Fetch List -> Check duplicates in DB -> Save new items.
        """
        try:
            logger.info("="*60)
            logger.info("📰 Starting ANNOUNCEMENTS sync job...")
            
            # 1. Fetch Titles and Links using the crawler
            links = self.crawler.fetch_links()
            logger.info(f"🔍 Found {len(links)} announcements on the site.")
            
            new_count = 0
            
            for item in links:
                # 2. Check DB: prevent duplicate entries by checking if the link exists
                if self.db_writer.is_exists(item['link']):
                    continue
                
                logger.info(f"✨ New Announcement: {item['title']}")
                
                # 3. Prepare Data Object
                data = {
                    "source_type": "website",
                    "title": item['title'],
                    "link": item['link'],
                }
                
                # 4. Save directly to DB
                self.db_writer.save_announcements(data)
                new_count += 1
            
            if new_count > 0:
                logger.info(f"✅ Saved {new_count} new announcements.")
            else:
                logger.info("💤 No new announcements found.")
                
            logger.info("="*60)
                
        except Exception as e:
            logger.error(f"❌ Error in announcements sync job: {e}", exc_info=True)
    
    def job_sync_all(self):
        """Wrapper to run all sync jobs sequentially."""
        self.job_sync_menu()
        self.job_sync_announcements()
    
    def run(self):
        """
        Starts the scheduler loop.
        Runs immediately once on startup, then repeats every X seconds.
        """
        logger.info("🚀 Data Pipeline Starting...")
        
        # Run once immediately so we don't wait for the first interval
        self.job_sync_all()
        
        # Schedule future runs
        schedule.every(self.sync_interval).seconds.do(self.job_sync_all)
        
        try:
            # Infinite loop to keep the script running
            while True:
                schedule.run_pending()
                time.sleep(1) # Sleep to prevent high CPU usage
        except KeyboardInterrupt:
            logger.info("\n🛑 Scheduler stopped by user")

if __name__ == "__main__":
    pipeline = DataPipeline()
    pipeline.run()