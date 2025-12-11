# backend/app/services/dining_service.py

from typing import Optional, Dict, Any
from app.db.mongo import db

async def fetch_menu_by_date(date_str: str) -> Optional[Dict[str, Any]]:
    """
    Fetch a single dining menu by its date string.
    Returns the raw dictionary from MongoDB or None if not found.
    """
    if db.db is None:
        raise ConnectionError("Database not connected")

    # The query logic lives here now
    menu = await db.db["yemekhane_listesi"].find_one({"date": date_str})
    
    return menu