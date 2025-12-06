# backend/app/models/schemas.py

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

class DiningMenuResponse(BaseModel):
    date: str
    day: Optional[str] = None
    soup: Optional[str] = None
    main_dish: Optional[str] = None
    side_dish: Optional[str] = None
    other: Optional[str] = None
    calories: Optional[int] = None

class ChatRequest(BaseModel):
    message: str
    user_id: Optional[str] = None

class AnnouncementResponse(BaseModel):
    id: str = Field(..., alias="_id") # Map Mongo's _id to id
    title: str
    link: str
    source_type: Optional[str] = "website"
    created_at: Optional[datetime] = None
    class Config:
        # This allows Pydantic to read data even if it's not a dict (e.g. Mongo object)
        from_attributes = True 
        populate_by_name = True
        
class ChatResponse(BaseModel):
    reply: str
    source: Optional[str] = None  # e.g., 'dining', 'announcement', 'ai'


class Announcement(BaseModel):
    title: str
    content: str
    source: str  # e.g., 'teams' or 'cse_website'
    url: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)


class DiningMenu(BaseModel):
    date: str  # Format YYYY-MM-DD
    soup: str
    main_dish: str
    side_dish: str
