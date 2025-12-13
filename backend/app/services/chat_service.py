# backend/app/services/chat_service.py

from datetime import datetime, timedelta
from typing import List, Dict, Any
import pytz
from app.db.mongo import db
from app.models.schemas import ChatRequest

# Constants moved here or imported from config
MAX_CONTEXT_MESSAGES = 50

async def fetch_dining_context(user_query: str = "") -> str:
    """
    Fetch ALL dining menu data from MongoDB so AI can find the specific date.
    Returns all available menus with formatted dates.
    """
    try:
        if db.db is None:
            print("❌ DATABASE ERROR: Not connected")
            return "DATABASE ERROR: Database not connected."

        # Get current time in Turkey timezone
        turkey_tz = pytz.timezone('Europe/Istanbul')
        now = datetime.now(turkey_tz)
        today_str = now.strftime("%Y-%m-%d")
        
        print(f"📅 Fetching all menus for AI. Today: {today_str}")
        
        # Fetch all menus (sorted by date)
        cursor = db.db["yemekhane_listesi"].find().sort("date", 1)
        menus = await cursor.to_list(length=None)
        
        if not menus:
            return "VERİTABANI BİLGİSİ: Yemek menüsü verisi bulunamadı."
        
        # Helper lists for formatting
        months_tr = ["", "Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran",
                     "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
        days_tr = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]
        
        context_lines = [
            f"BUGÜNÜN TARİHİ: {today_str}",
            "",
            "VERİTABANINDAKİ TÜM YEMEK MENÜLERİ:",
            "=" * 60
        ]
        
        for menu in menus:
            date_str = menu.get('date', 'Bilinmeyen')
            
            # Format date logic
            try:
                date_obj = datetime.strptime(date_str, "%Y-%m-%d")
                formatted_date = f"{date_obj.day} {months_tr[date_obj.month]} {days_tr[date_obj.weekday()]}"
                
                if date_str == today_str:
                    date_display = f"BUGÜN - {formatted_date} ({date_str})"
                elif date_str == (now + timedelta(days=1)).strftime("%Y-%m-%d"):
                    date_display = f"YARIN - {formatted_date} ({date_str})"
                elif date_obj < now:
                    date_display = f"GEÇMİŞ - {formatted_date} ({date_str})"
                else:
                    date_display = f"GELECEK - {formatted_date} ({date_str})"
            except:
                date_display = f"{date_str}"
            
            # Build menu items
            menu_items = []
            if menu.get('main_dish'): menu_items.append(f"  Ana Yemek: {menu['main_dish']}")
            if menu.get('side_dish'): menu_items.append(f"  Garnitür: {menu['side_dish']}")
            if menu.get('soup'): menu_items.append(f"  Çorba: {menu['soup']}")
            if menu.get('other'): menu_items.append(f"  Diğer: {menu['other']}")
            if menu.get('calories'): menu_items.append(f"  Kalori: {menu['calories']} kcal")
            
            context_lines.append(f"\n📅 {date_display}")
            context_lines.extend(menu_items if menu_items else ["  (Menü bilgisi eksik)"])
            context_lines.append(f"  Lokasyon: {menu.get('location', 'Yemekhane')}")
        
        return "\n".join(context_lines)
        
    except Exception as e:
        print(f"❌ Error fetching dining context: {e}")
        return f"Error fetching dining menu: {str(e)}"


# ==============================================================================
# 📦 RAW DATA FUNCTIONS (For Strategy Pattern)
# ==============================================================================
# These functions return raw MongoDB documents as List[Dict].
# The Strategy classes are responsible for formatting this data for LLM.
# This follows the principle: "Service fetches data, Strategy formats it."
# ==============================================================================

async def fetch_dining_data_raw() -> List[Dict[str, Any]]:
    """
    Fetch ALL dining menu data from MongoDB as raw documents.
    
    Returns:
        List of menu documents with keys: date, main_dish, side_dish, 
        soup, other, calories, location
    """
    try:
        if db.db is None:
            return []
        
        cursor = db.db["yemekhane_listesi"].find().sort("date", 1)
        menus = await cursor.to_list(length=None)
        return menus if menus else []
        
    except Exception as e:
        print(f"❌ Error fetching raw dining data: {e}")
        return []


async def fetch_announcements_data_raw() -> List[Dict[str, Any]]:
    """
    Fetch recent announcements from MongoDB as raw documents.
    
    Returns:
        List of announcement documents with keys: title, content, 
        link, created_at
    """
    try:
        if db.db is None:
            return []
        
        cursor = db.db["cse_akdeniz_announcements"].find().sort("created_at", -1).limit(30)
        announcements = await cursor.to_list(length=30)
        return announcements if announcements else []
        
    except Exception as e:
        print(f"❌ Error fetching raw announcements data: {e}")
        return []


async def fetch_announcements_context() -> str:
    """
    Fetch the 10 most recent announcements from MongoDB.
    """
    try:
        if db.db is None:
            return "DB Error: Not connected"

        cursor = db.db["cse_akdeniz_announcements"].find().sort("created_at", -1).limit(30)
        announcements = await cursor.to_list(length=30)
        
        if not announcements:
            return "VERİTABANI BİLGİSİ: Duyuru bulunamadı."
        
        context_lines = [f"VERİTABANI - DUYURULAR (Son {len(announcements)} Duyuru):"]
        
        for i, ann in enumerate(announcements, 1):
            date_str = str(ann.get("created_at", ""))
            if isinstance(ann.get("created_at"), datetime):
                date_str = ann["created_at"].strftime("%Y-%m-%d")
            
            content = ann.get("content", "")
            content_preview = content[:200] + "..." if len(content) > 200 else content
            
            context_lines.append(
                f"{i}. {ann.get('title', 'Başlık Yok')} (Tarih: {date_str})\n"
                f"   Link: {ann.get('link', '#')}\n"
                f"   İçerik: {content_preview}"
            )
        
        return "\n".join(context_lines)

    except Exception as e:
        return f"Error fetching announcements: {str(e)}"


async def fetch_conversation_history(group_id: str, limit: int = MAX_CONTEXT_MESSAGES) -> str:
    """
    Fetch recent conversation messages from MongoDB.
    """
    try:
        if db.db is None:
            return "Henüz grup sohbetinde mesaj yok."
        
        cursor = db.db["messages"].find({"group.id": group_id}).sort("timestamp", -1).limit(limit)
        messages = await cursor.to_list(length=limit)
        
        if not messages:
            return "Henüz grup sohbetinde mesaj yok."
        
        messages.reverse()
        
        formatted_messages = []
        for msg in messages:
            sender = msg.get("from", {}).get("name", "Bilinmeyen")
            text = msg.get("content", {}).get("text", "[Medya]")
            
            ts = msg.get("timestamp")
            time_str = ts.strftime("%H:%M") if isinstance(ts, datetime) else "--:--"
            
            formatted_messages.append(f"[{time_str}] {sender}: {text}")
        
        return f"Son {len(messages)} mesaj:\n" + "\n".join(formatted_messages)
        
    except Exception as e:
        print(f"Error fetching history: {e}")
        return "Sohbet geçmişi alınamadı."


async def save_message_to_db(req: ChatRequest, role: str, content: str):
    """
    Save message to MongoDB. role: 'user' or 'assistant'
    """
    if db.db is None:
        print("❌ DB not connected, skipping save.")
        return

    ts = datetime.fromtimestamp(req.timestamp) if req.timestamp else datetime.utcnow()

    document = {
        "group": {"id": req.group_id, "name": req.group_name},
        "from": {
            "id": req.user_id if role == 'user' else "bot",
            "name": req.sender_name if role == 'user' else "CSE Bot"
        },
        "content": {"text": content},
        "role": role,
        "timestamp": ts,
        "is_mention": req.is_mention if role == 'user' else False
    }
    
    await db.db["messages"].insert_one(document)
    print(f"💾 Saved {role} message to DB.")