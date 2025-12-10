# backend/app/models/schemas.py

from datetime import datetime
from typing import Optional, Any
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
    user_id: Optional[str] = None  # Sender's phone number/ID
    sender_name: Optional[str] = "Unknown"
    group_id: Optional[str] = None
    group_name: Optional[str] = None
    timestamp: Optional[int] = None # Unix timestamp from WhatsApp
    is_mention: bool = False  # Flag: did the user tag the bot?

class ChatResponse(BaseModel):
    reply: Optional[str] = None # Can be None if no reply is needed
    source: Optional[str] = None 
    should_reply: bool = False # Explicit flag for the frontend

class AnnouncementResponse(BaseModel):
    id: str = Field(..., alias="_id")
    title: str
    link: str
    source_type: Optional[str] = "website"
    created_at: Optional[datetime] = None
    class Config:
        from_attributes = True 
        populate_by_name = True