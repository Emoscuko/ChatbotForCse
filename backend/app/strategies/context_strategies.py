# backend/app/strategies/context_strategies.py
# ==============================================================================
# 🎯 STRATEGY PATTERN - Context Fetching & Formatting
# ==============================================================================
# Each Strategy is responsible for:
# 1. Fetching RAW data from the Service layer
# 2. Formatting that data into a string optimized for LLM consumption
#
# This follows the Strategy Pattern principle: "encapsulate algorithms"
# The formatting logic (prompt engineering) is the "algorithm" here.
# ==============================================================================

from abc import ABC, abstractmethod
from datetime import datetime, timedelta
from typing import List, Dict, Any
import pytz

from app.services.chat_service import (
    fetch_dining_data_raw,
    fetch_announcements_data_raw
)


# --- 1. The Strategy Interface ---
class ContextStrategy(ABC):
    """
    The common interface that all strategies must implement.
    This ensures the controller doesn't need to know the details of the specific strategy.
    """
    @abstractmethod
    async def fetch(self, query: str) -> str:
        """
        Fetch and format context data for LLM consumption.
        
        Args:
            query: User's input query (may be unused by some strategies)
            
        Returns:
            Formatted string ready for LLM context injection
        """
        pass


# --- 2. Concrete Strategies (with embedded formatting logic) ---

class DiningStrategy(ContextStrategy):
    """
    Strategy for fetching and formatting dining/cafeteria menu data.
    
    Responsibilities:
    - Fetch raw menu data from MongoDB via service layer
    - Format dates in Turkish (Pazartesi, Salı, etc.)
    - Mark today's menu, tomorrow's menu, past/future menus
    - Create LLM-readable context with emojis and clear structure
    """
    
    # Turkish month and day names for localization
    MONTHS_TR = ["", "Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran",
                 "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
    DAYS_TR = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]
    
    async def fetch(self, query: str) -> str:
        """Fetch raw dining data and format for LLM."""
        raw_menus = await fetch_dining_data_raw()
        return self._format_for_llm(raw_menus)
    
    def _format_for_llm(self, menus: List[Dict[str, Any]]) -> str:
        """
        Transform raw menu data into LLM-optimized context string.
        
        This is the "algorithm" part of the Strategy - the formatting logic
        that was previously scattered in the service layer.
        """
        if not menus:
            return "VERİTABANI BİLGİSİ: Yemek menüsü verisi bulunamadı."
        
        # Get current time in Turkey timezone
        turkey_tz = pytz.timezone('Europe/Istanbul')
        now = datetime.now(turkey_tz)
        today_str = now.strftime("%Y-%m-%d")
        
        context_lines = [
            f"BUGÜNÜN TARİHİ: {today_str}",
            "",
            "VERİTABANINDAKİ TÜM YEMEK MENÜLERİ:",
            "=" * 60
        ]
        
        for menu in menus:
            date_str = menu.get('date', 'Bilinmeyen')
            date_display = self._format_date_display(date_str, now, today_str)
            menu_items = self._format_menu_items(menu)
            
            context_lines.append(f"\n📅 {date_display}")
            context_lines.extend(menu_items if menu_items else ["  (Menü bilgisi eksik)"])
            context_lines.append(f"  Lokasyon: {menu.get('location', 'Yemekhane')}")
        
        return "\n".join(context_lines)
    
    def _format_date_display(self, date_str: str, now: datetime, today_str: str) -> str:
        """Format a date string with relative indicators (BUGÜN, YARIN, etc.)"""
        try:
            date_obj = datetime.strptime(date_str, "%Y-%m-%d")
            formatted_date = f"{date_obj.day} {self.MONTHS_TR[date_obj.month]} {self.DAYS_TR[date_obj.weekday()]}"
            
            if date_str == today_str:
                return f"BUGÜN - {formatted_date} ({date_str})"
            elif date_str == (now + timedelta(days=1)).strftime("%Y-%m-%d"):
                return f"YARIN - {formatted_date} ({date_str})"
            elif date_obj < now:
                return f"GEÇMİŞ - {formatted_date} ({date_str})"
            else:
                return f"GELECEK - {formatted_date} ({date_str})"
        except (ValueError, IndexError):
            return date_str
    
    def _format_menu_items(self, menu: Dict[str, Any]) -> List[str]:
        """Extract and format menu items with emojis."""
        items = []
        if menu.get('main_dish'): items.append(f"  🍖 Ana Yemek: {menu['main_dish']}")
        if menu.get('side_dish'): items.append(f"  🥗 Garnitür: {menu['side_dish']}")
        if menu.get('soup'): items.append(f"  🍲 Çorba: {menu['soup']}")
        if menu.get('other'): items.append(f"  🍰 Diğer: {menu['other']}")
        if menu.get('calories'): items.append(f"  ⚡ Kalori: {menu['calories']} kcal")
        return items


class AnnouncementStrategy(ContextStrategy):
    """
    Strategy for fetching and formatting university announcements.
    
    Responsibilities:
    - Fetch raw announcement data from MongoDB via service layer
    - Format with numbering, dates, and content previews
    - Include links for reference
    """
    
    async def fetch(self, query: str) -> str:
        """Fetch raw announcements and format for LLM."""
        raw_announcements = await fetch_announcements_data_raw()
        return self._format_for_llm(raw_announcements)
    
    def _format_for_llm(self, announcements: List[Dict[str, Any]]) -> str:
        """Transform raw announcement data into LLM-optimized context string."""
        if not announcements:
            return "VERİTABANI BİLGİSİ: Duyuru bulunamadı."
        
        context_lines = [f"VERİTABANI - DUYURULAR (Son {len(announcements)} Duyuru):"]
        
        for i, ann in enumerate(announcements, 1):
            date_str = self._format_announcement_date(ann.get("created_at"))
            content = ann.get("content", "")
            content_preview = content[:200] + "..." if len(content) > 200 else content
            
            context_lines.append(
                f"{i}. {ann.get('title', 'Başlık Yok')} (Tarih: {date_str})\n"
                f"   Link: {ann.get('link', '#')}\n"
                f"   İçerik: {content_preview}"
            )
        
        return "\n".join(context_lines)
    
    def _format_announcement_date(self, created_at: Any) -> str:
        """Format announcement date, handling various input types."""
        if isinstance(created_at, datetime):
            return created_at.strftime("%Y-%m-%d")
        return str(created_at) if created_at else "Bilinmiyor"


class GeneralStrategy(ContextStrategy):
    """
    Fallback strategy for general queries with no specific data source.
    
    Returns a simple message indicating no database context is needed.
    """
    
    async def fetch(self, query: str) -> str:
        return "GENEL SORU - Veritabanında ilgili spesifik bilgi yok. Genel bilgi ile yanıt ver."


# ==============================================================================
# 🏭 FACTORY REGISTRY
# ==============================================================================
# This dictionary serves as the "Menu" for the factory.
# It maps an input key ("intent") to the Strategy CLASS (not instance!).
#
# ⚠️ CRITICAL: We store CLASS REFERENCES, not instances.
# ✅ EXPLICIT: All intents including "general" are explicitly defined
# ==============================================================================
STRATEGY_MAP: dict[str, type[ContextStrategy]] = {
    "dining": DiningStrategy,
    "announcement": AnnouncementStrategy,
    "general": GeneralStrategy,  # Explicit is better than implicit!
}


# ==============================================================================
# 🏭 FACTORY METHOD (True Factory Pattern)
# ==============================================================================
def get_context_strategy(intent: str) -> ContextStrategy:
    """
    True Factory Method implementation.
    
    Input: A string representing the user's intent (e.g., 'dining').
    Output: A NEW Strategy object capable of handling that intent.
    
    Key Difference from Singleton:
        - Factory CREATES new instances on each call
        - Singleton RETURNS the same instance on each call
    
    This design ensures:
        1. No state leakage between requests
        2. Thread safety (no shared mutable state)
        3. Consistent behavior for all intents
    """
    # Get the Strategy CLASS from the registry
    # Default to GeneralStrategy for unknown intents (defense in depth)
    StrategyClass = STRATEGY_MAP.get(intent, GeneralStrategy)
    
    # Instantiate and return a FRESH object every time
    return StrategyClass()