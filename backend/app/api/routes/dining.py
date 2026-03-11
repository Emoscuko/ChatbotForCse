# backend/app/api/routes/dining.py

import logging

from fastapi import APIRouter, HTTPException
from app.models.schemas import DiningMenuResponse
from app.services.dining_service import fetch_menu_by_date  # <--- Import service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/dining", tags=["dining"])

@router.get("/{date_str}", response_model=DiningMenuResponse)
async def get_dining_menu_by_date(date_str: str):
    """
    Get the dining menu for a specific date (Format: YYYY-MM-DD).
    Example: /dining/2025-11-17
    """
    try:
        # Delegate data fetching to the Service layer
        menu = await fetch_menu_by_date(date_str)

        if not menu:
            raise HTTPException(
                status_code=404, 
                detail=f"No menu found for date: {date_str}"
            )

        # Convert raw Dict to Pydantic Model
        return DiningMenuResponse(
            date=menu.get("date"),
            day=menu.get("day"),
            soup=menu.get("soup"),
            main_dish=menu.get("main_dish"),
            side_dish=menu.get("side_dish"),
            other=menu.get("other"),
            calories=menu.get("calories")
        )

    except HTTPException:
        raise
    except ConnectionError:
        raise HTTPException(status_code=503, detail="Database not connected")
    except Exception as e:
        logger.error(f"Error in dining route: {e}")
        raise HTTPException(status_code=500, detail="Internal Server Error")