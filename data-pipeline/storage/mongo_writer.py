# data-pipeline/storage/mongo_writer.py

import os
import threading
from pymongo import MongoClient
from datetime import datetime
from dotenv import load_dotenv
from typing import Optional

load_dotenv()


class MongoWriter:
    """
    MongoDB writer for data pipeline operations.
    
    Handles saving announcements and menu items to MongoDB.
    """
    
    def __init__(self):
        """
        Initialize MongoDB connection.
        
        Note: This constructor should not be called directly.
        Use get_mongo_writer() for thread-safe singleton access.
        """
        # It reads the same .env file as your backend!
        uri = os.getenv("MONGO_CONNECTION_STRING", "mongodb://localhost:27017")
        self.client = MongoClient(uri)
        self.db = self.client["ChatBotCse"] 
        
        self.announcements_collection = self.db["cse_akdeniz_announcements"]
        self.menu_collection = self.db["yemekhane_listesi"]
        print("🔌 MongoDB Connection Initialized")

    def is_exists(self, link: str) -> bool:
        """Check if an announcement with this link already exists."""
        return self.announcements_collection.find_one({"link": link}) is not None

    def save_announcements(self, data: dict) -> None:
        """Save an announcement to the database."""
        document = {
            **data,
            "created_at": datetime.utcnow(),
            "scraped_at": datetime.utcnow()
        }
        self.announcements_collection.insert_one(document)
        print(f"✅ Announcement Saved: {data['title']}")

    def save_menu_items(self, menu_list: list) -> None:
        """Saves the list of daily menus."""
        if not menu_list: 
            return
        
        for item in menu_list:
            # Update if date exists, Insert if new
            self.menu_collection.update_one(
                {"date": item["date"]}, 
                {"$set": item}, 
                upsert=True
            )
        print(f"✅ Saved {len(menu_list)} menu items.")


# ==============================================================================
# 🔒 THREAD-SAFE LAZY SINGLETON
# ==============================================================================
# We use lazy initialization instead of creating the instance at import time.
# 
# WHY THIS IS BETTER:
# 1. Test Friendly: Unit tests can import this module without connecting to MongoDB
# 2. Fail-Safe: If MongoDB is unavailable at import time, the module still loads
# 3. Error Messages: Connection errors happen in a controlled context, not during import
# 4. Thread-Safe: Double-check locking prevents race conditions
# ==============================================================================

_mongo_writer_instance: Optional[MongoWriter] = None
_mongo_writer_lock = threading.Lock()


def get_mongo_writer() -> MongoWriter:
    """
    Factory function for lazy, thread-safe MongoWriter singleton.
    
    The connection is only established on the first call, not at import time.
    This makes the module testable and prevents import-time side effects.
    
    Returns:
        Configured MongoWriter singleton instance
        
    Thread Safety:
        Uses double-check locking pattern to ensure only one instance is created.
    """
    global _mongo_writer_instance
    
    # Fast path: if already initialized, return immediately
    if _mongo_writer_instance is not None:
        return _mongo_writer_instance
    
    # Slow path: acquire lock and initialize
    with _mongo_writer_lock:
        # Double-check: another thread might have initialized while we waited
        if _mongo_writer_instance is None:
            _mongo_writer_instance = MongoWriter()
    
    return _mongo_writer_instance


def reset_mongo_writer() -> None:
    """
    Reset the MongoWriter singleton instance.
    Useful for testing or reconfiguration.
    """
    global _mongo_writer_instance
    with _mongo_writer_lock:
        if _mongo_writer_instance is not None:
            _mongo_writer_instance.client.close()
            _mongo_writer_instance = None
    print("🔌 MongoDB Connection Reset")