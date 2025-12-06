# backend/app/api/routes/announcements.py

from fastapi import APIRouter, HTTPException
from typing import List
from app.db.mongo import db
from app.models.schemas import AnnouncementResponse

router = APIRouter(prefix="/announcements", tags=["announcements"])

@router.get("/", response_model=List[AnnouncementResponse])
async def get_latest_announcements():
    """
    Fetch the latest 10 announcements from the database.
    """
    try:
        if db.db is None:
            raise HTTPException(status_code=503, detail="Database not connected")

        # 1. Query: Sort by 'created_at' descending (-1) and take 10
        cursor = (
            db.db["cse_akdeniz_announcements"]
            .find()
            .sort("created_at", -1)
            .limit(10)
        )
        
        # 2. Convert cursor to list
        announcements = await cursor.to_list(length=10)
        
        # 3. Process data to match Schema (Convert ObjectId to string)
        results = []
        for ann in announcements:
            # Create a clean dictionary for Pydantic
            results.append({
                "_id": str(ann["_id"]),
                "title": ann.get("title"),
                "link": ann.get("link"),
                "source_type": ann.get("source_type"),
                "created_at": ann.get("created_at")
            })
            
        return results

    except Exception as e:
        # Log the error (optional) and return 500
        print(f"Error fetching announcements: {e}")
        raise HTTPException(status_code=500, detail=str(e))