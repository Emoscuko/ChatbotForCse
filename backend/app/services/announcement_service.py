# backend/app/services/announcement_service.py

from typing import List, Dict, Any
from app.db.mongo import db

async def fetch_latest_announcements(limit: int = 10) -> List[Dict[str, Any]]:
    """
    Fetch the latest announcements from the database.
    Handles sorting, limiting, and converting ObjectId to string.
    """
    if db.db is None:
        raise ConnectionError("Database not connected")

    # 1. Query: Sort by 'created_at' descending (-1) and take limit
    cursor = (
        db.db["cse_akdeniz_announcements"]
        .find()
        .sort("created_at", -1)
        .limit(limit)
    )
    
    # 2. Convert cursor to list
    raw_announcements = await cursor.to_list(length=limit)
    
    # 3. Process data (Clean up for Pydantic)
    results = []
    for ann in raw_announcements:
        results.append({
            "_id": str(ann["_id"]),  # Convert ObjectId to string here
            "title": ann.get("title"),
            "link": ann.get("link"),
            "source_type": ann.get("source_type"),
            "created_at": ann.get("created_at")
        })
        
    return results