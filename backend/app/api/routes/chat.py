from fastapi import APIRouter, HTTPException
from app.models.schemas import ChatRequest, ChatResponse
from app.llm_engine.classifier import decide_intent
from app.llm_engine.gemini_client import generate_response
from app.db.mongo import db
import logging

router = APIRouter(prefix="/chat", tags=["chat"])
logger = logging.getLogger(__name__)

# --- SYSTEM PROMPTS (Only for non-dining tasks) ---
ANNOUNCEMENT_PROMPT = (
    "Sen bir duyuru asistanısın. Sana son 10 duyuru verilecek. "
    "Kullanıcının sorusuyla en alakalı duyuruyu bul, özetle ve mutlaka LİNKİNİ ver. "
    "Alakasız duyuruları dahil etme."
)

GENERAL_PROMPT = "Sen yardımsever bir üniversite asistanısın. Kısa ve öz Türkçe cevap ver."

# --- STRATEGIES ---

async def execute_dining_strategy(params: dict) -> str:
    """
    Fetches the menu and returns a STATIC formatted string.
    No LLM generation is performed here.
    """
    target_date = params.get("date")
    
    if not target_date:
        return "⚠️ Üzgünüm, hangi tarih için yemek sorduğunuzu anlayamadım."

    logger.info(f"Strategy: Fetching menu for {target_date}")

    if db.db is None: 
        return "⚠️ Veritabanı bağlantı hatası."

    # Query DB directly
    # Note: Ensure your collection name matches what is in mongo_writer.py
    menu = await db.db["yemekhane_listesi"].find_one({"date": target_date})

    if not menu:
        return f"📅 *{target_date}* tarihi için yemek listesi henüz açıklanmadı veya bulunamadı."

    # STATIC FORMATTING (No Gemini involved)
    # Uses markdown which works well on WhatsApp and can be parsed by Mobile App
    formatted_reply = (
        f"🍽️ *{menu.get('date')} ({menu.get('day')}) Menüsü*\n"
        f"───────────────────\n"
        f"🥣 *Çorba:* {menu.get('soup', 'Belirtilmemiş')}\n"
        f"🥘 *Ana Yemek:* {menu.get('main_dish', 'Belirtilmemiş')}\n"
        f"🍚 *Yan Yemek:* {menu.get('side_dish', 'Belirtilmemiş')}\n"
        f"🥗 *Diğer:* {menu.get('other', 'Belirtilmemiş')}\n"
        f"🔥 *Kalori:* {menu.get('calories', '---')} kcal"
    )
    return formatted_reply


async def execute_announcement_strategy_context() -> str:
    """
    Fetches announcements to be used as CONTEXT for Gemini.
    """
    if db.db is None: return "Veritabanı hatası."
    
    cursor = db.db["cse_akdeniz_announcements"].find().sort("created_at", -1).limit(10)
    items = await cursor.to_list(length=10)
    
    if not items: return "Hiç duyuru bulunamadı."
    
    lines = ["SON DUYURULAR:"]
    for i, item in enumerate(items, 1):
        lines.append(f"{i}. {item.get('title')} (Link: {item.get('link')})")
        
    return "\n".join(lines)


# --- MAIN ENDPOINT ---

@router.post("/", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest) -> ChatResponse:
    try:
        # 1. ONE-PASS CLASSIFICATION & EXTRACTION (Gemini Call #1)
        classification_result = await decide_intent(request.message)
        
        intent = classification_result.get("intent")
        params = classification_result.get("params", {})
        
        logger.info(f"Classified: {intent} | Params: {params}")

        reply = ""

        # 2. SELECT PATH
        if intent == "dining":
            # PATH A: DINING (Static Response - FAST & CHEAP)
            # We skip the second Gemini call entirely.
            reply = await execute_dining_strategy(params)
            
        elif intent == "announcement":
            # PATH B: ANNOUNCEMENT (RAG - Context + Gemini Call #2)
            context = await execute_announcement_strategy_context()
            reply = await generate_response(
                system_instruction=ANNOUNCEMENT_PROMPT,
                user_query=request.message,
                context_data=context
            )
            
        else:
            # PATH C: GENERAL (Gemini Call #2)
            reply = await generate_response(
                system_instruction=GENERAL_PROMPT,
                user_query=request.message,
                context_data="Genel sohbet."
            )

        return ChatResponse(reply=reply, source=intent)

    except Exception as e:
        logger.error(f"Chat error: {e}")
        raise HTTPException(status_code=500, detail=str(e))