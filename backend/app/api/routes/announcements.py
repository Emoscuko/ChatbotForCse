# backend/app/api/routes/announcements.py

import logging

from fastapi import APIRouter, HTTPException
from typing import List
from app.models.schemas import AnnouncementResponse
from app.services.announcement_service import fetch_latest_announcements # <--- Import Service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/announcements", tags=["announcements"])

@router.get("/", response_model=List[AnnouncementResponse])
async def get_latest_announcements():
    """
    Fetch the latest 10 announcements from the database.
    """
    try:
        # Delegate logic to the Service Layer
        announcements = await fetch_latest_announcements(limit=10)
        return announcements

    except ConnectionError:
        raise HTTPException(status_code=503, detail="Database not connected")
    except Exception as e:
        logger.error(f"Error fetching announcements: {e}")
        raise HTTPException(status_code=500, detail="Internal Server Error")