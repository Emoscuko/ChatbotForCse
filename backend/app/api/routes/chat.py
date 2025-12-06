# backend/app/api/routes/chat.py

from datetime import datetime, date as date_type
from typing import Optional, List, Dict

from fastapi import APIRouter, HTTPException

from app.models.schemas import ChatRequest, ChatResponse
from app.llm_engine.classifier import decide_intent
from app.llm_engine.gemini_client import generate_response
from app.db.mongo import db

router = APIRouter(prefix="/chat", tags=["chat"])

# Conversation context settings
MAX_CONTEXT_MESSAGES = 50

# Updated System Instruction to encourage using links
SYSTEM_INSTRUCTION = (
    "Sen Akdeniz Üniversitesi Bilgisayar Mühendisliği (CSE) bölümü için geliştirilmiş yardımcı bir botsun. "
    "Görevlerin: Öğrencilerin sorularını yanıtla, grup sohbetindeki mesajları takip edip bağlamı anla, "
    "samimi ve yardımsever Türkçe yanıtlar ver. Önemli kurallar: Kısa ve öz cevaplar ver, "
    "emoji kullanabilirsin ama abartma, öğrencilere 'sen' diye hitap et. "
    "Eğer duyurular hakkında soru gelirse, mutlaka ilgili duyurunun linkini paylaş."
)


async def _fetch_dining_context() -> str:
    """
    Fetch today's dining menu from MongoDB.
    """
    try:
        today = date_type.today().strftime("%Y-%m-%d")
        
        # Check if DB is connected
        if db.db is None:
            return "DATABASE ERROR: Database not connected."

        menu = await db.db["dining"].find_one({"date": today})
        
        if not menu:
            return f"VERİTABANI BİLGİSİ: {today} tarihi için yemek listesi bulunamadı."
        
        items = menu.get('items', [])
        location = menu.get('location', 'Akdeniz Üniversitesi Yemekhanesi')
        
        if items:
            menu_str = ", ".join(items)
            context = f"VERİTABANI BİLGİSİ ({today} Menüsü - {location}): {menu_str}"
        else:
            context = "VERİTABANI BİLGİSİ: Menü kaydı var ama içi boş."
        
        return context
    except Exception as e:
        print(f"DEBUG ERROR: {str(e)}")
        return f"Error fetching dining menu: {str(e)}"


async def _fetch_announcements_context() -> str:
    """
    Fetch the 10 most recent announcements from MongoDB to let AI decide relevance.
    Includes Title and Link.
    """
    try:
        if db.db is None:
            return "DB Error: Not connected"

        # 1. Fetch latest 10 announcements (Updated from 3)
        cursor = (
            db.db["announcements"]
            .find()
            .sort("created_at", -1)
            .limit(10) 
        )
        announcements = await cursor.to_list(length=10)
        
        if not announcements:
            return "No recent announcements found in database."
        
        # 2. Format them for the AI Context
        # Format: "1. [Title] (Link: url)"
        context_lines = ["Latest 10 Announcements (Check if relevant to user query):"]
        
        for i, ann in enumerate(announcements, 1):
            title = ann.get("title", "No Title")
            # Using 'link' field as seen in your screenshot
            link = ann.get("link", "#")
            
            # Combine them so AI can see both
            context_lines.append(f"{i}. {title} (Link: {link})")
        
        return "\n".join(context_lines)

    except Exception as e:
        return f"Error fetching announcements: {str(e)}"


async def _fetch_conversation_history(group_id: str, limit: int = MAX_CONTEXT_MESSAGES) -> str:
    """
    Fetch recent conversation messages from MongoDB for context.
    Similar to aiService.js getRecentMessages function.
    """
    try:
        if db.db is None:
            return "Henüz grup sohbetinde mesaj yok."
        
        # Fetch recent messages from the group
        cursor = (
            db.db["messages"]
            .find({"group.id": group_id})
            .sort("timestamp", -1)
            .limit(limit)
        )
        messages = await cursor.to_list(length=limit)
        
        if not messages:
            return "Henüz grup sohbetinde mesaj yok."
        
        # Reverse to get chronological order (oldest first)
        messages.reverse()
        
        # Format messages for context
        formatted_messages = []
        for msg in messages:
            sender = msg.get("from", {}).get("name", "Bilinmeyen")
            text = msg.get("content", {}).get("text", "[Medya]")
            timestamp = msg.get("timestamp")
            
            # Format timestamp
            if isinstance(timestamp, datetime):
                time_str = timestamp.strftime("%H:%M")
            else:
                time_str = "--:--"
            
            formatted_messages.append(f"[{time_str}] {sender}: {text}")
        
        context = f"Son {len(messages)} mesaj:\n" + "\n".join(formatted_messages)
        return context
        
    except Exception as e:
        print(f"Error fetching conversation history: {str(e)}")
        return "Sohbet geçmişi alınamadı."


@router.post("/", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest) -> ChatResponse:
    try:
        # Step 1: Determine intent (now async)
        intent = await decide_intent(request.message)
        
        # Step 2: Fetch context based on intent
        if intent == "dining":
            context_data = await _fetch_dining_context()
        elif intent == "announcement":
            # This now gets the top 10 items with links
            context_data = await _fetch_announcements_context()
        else:
            context_data = "General conversation."
        
        # Step 3: Fetch conversation history for context
        # Use group_id from user_id if provided, otherwise use default
        group_id = request.user_id if request.user_id else "120363181527071721@g.us"
        conversation_context = await _fetch_conversation_history(group_id)
        
        # Step 4: Generate response from Gemini with conversation history
        # Gemini will look at the context data and conversation history
        reply = await generate_response(
            system_instruction=SYSTEM_INSTRUCTION,
            user_query=request.message,
            context_data=context_data,
            conversation_history=conversation_context
        )
        
        # Step 5: Return response
        return ChatResponse(
            reply=reply,
            source=intent
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing chat request: {str(e)}"
        )