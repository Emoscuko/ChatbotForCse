import os
import logging
from pymongo import MongoClient
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

class MongoWriter:
    def __init__(self):
        # It reads the same .env file as your backend!
        uri = os.getenv("MONGO_CONNECTION_STRING", "mongodb://localhost:27017")
        db_name = os.getenv("MONGO_DB_NAME", "ChatBotCse")
        self.client = MongoClient(uri)
        self.db = self.client[db_name]
        
        self.announcements_collection = self.db["cse_akdeniz_announcements"]
        self.menu_collection = self.db["yemekhane_listesi"]
        logger.info("MongoDB Connection Initialized")

    def is_exists(self, link):
        return self.announcements_collection.find_one({"link": link}) is not None

    def save_announcements(self, data):
        document = {
            **data,
            "created_at": datetime.now(timezone.utc),
            "scraped_at": datetime.now(timezone.utc)
        }
        self.announcements_collection.insert_one(document)
        logger.info(f"Announcement Saved: {data['title']}")

    def save_menu_items(self, menu_list: list):
        """Saves the list of daily menus."""
        if not menu_list: return
        
        for item in menu_list:
            # Update if date exists, Insert if new
            self.menu_collection.update_one(
                {"date": item["date"]}, 
                {"$set": item}, 
                upsert=True
            )
        logger.info(f"Saved {len(menu_list)} menu items.")

# --- SINGLETON INSTANCE ---
# Create the instance here. 
# When other files import 'mongo_writer', they use this pre-connected object.
mongo_writer = MongoWriter()