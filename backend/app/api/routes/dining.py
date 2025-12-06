from fastapi import APIRouter, HTTPException
from app.db.mongo import db
from app.models.schemas import DiningMenuResponse

router = APIRouter(prefix="/dining", tags=["dining"])

@router.get("/{date_str}", response_model=DiningMenuResponse)
async def get_dining_menu_by_date(date_str: str):
    """
    Get the dining menu for a specific date (Format: YYYY-MM-DD).
    Example: /dining/2025-11-17
    """
    
    # 1. Check DB Connection
    if db.db is None:
        raise HTTPException(status_code=503, detail="Database not connected")

    # 2. Query MongoDB for that exact date
    # Based on your image, the field is stored simply as "date": "2025-11-17"
    menu = await db.db["yemekhane_listesi"].find_one({"date": date_str})

    if not menu:
        raise HTTPException(
            status_code=404, 
            detail=f"No menu found for date: {date_str}"
        )

    # 3. Map the MongoDB document to our Pydantic Schema
    # We use .get() to handle cases where a specific dish might be missing
    return DiningMenuResponse(
        date=menu.get("date"),
        day=menu.get("day"),
        soup=menu.get("soup"),
        main_dish=menu.get("main_dish"),
        side_dish=menu.get("side_dish"),
        other=menu.get("other"),
        calories=menu.get("calories")
    )