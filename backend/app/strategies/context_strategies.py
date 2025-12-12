# backend/app/strategies/context_strategies.py

from abc import ABC, abstractmethod
from app.services.chat_service import (
    fetch_dining_context,
    fetch_announcements_context
)

# --- 1. The Strategy Interface ---
class ContextStrategy(ABC):
    """
    The common interface that all strategies must implement.
    This ensures the controller doesn't need to know the details of the specific strategy.
    """
    @abstractmethod
    async def fetch(self, query: str) -> str:
        pass

# --- 2. Concrete Strategies ---

class DiningStrategy(ContextStrategy):
    async def fetch(self, query: str) -> str:
        return await fetch_dining_context(query)

class AnnouncementStrategy(ContextStrategy):
    async def fetch(self, query: str) -> str:
        return await fetch_announcements_context()

class GeneralStrategy(ContextStrategy):
    async def fetch(self, query: str) -> str:
        return "GENEL SORU - Veritabanında bilgi yok."

# ==============================================================================
# 🏭 FACTORY REGISTRY
# ==============================================================================
# This dictionary serves as the "Menu" for the factory.
# It maps an input key ("intent") to the specific Strategy implementation.
STRATEGY_MAP = {
    "dining": DiningStrategy(),
    "announcement": AnnouncementStrategy(),
}

# ==============================================================================
# 🏭 FACTORY METHOD
# ==============================================================================
def get_context_strategy(intent: str) -> ContextStrategy:
    """
    This acts as a Simple Factory.
    
    Input: A string representing the user's intent (e.g., 'dining').
    Output: The correct Strategy object capable of handling that intent.
    
    Benefit: The 'chat.py' route doesn't need a massive if/else block like:
        if intent == 'dining': ...
        elif intent == 'announcement': ...
    It just asks the factory: "Give me the strategy for 'dining'."
    """
    
    # "get" is the creation mechanism here. 
    # If the key exists, return the specific strategy.
    # If not, return the default (GeneralStrategy).
    return STRATEGY_MAP.get(intent, GeneralStrategy())