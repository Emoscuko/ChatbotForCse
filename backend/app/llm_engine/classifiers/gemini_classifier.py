import logging
import json
import datetime
from typing import Dict, Any, Set
from .base import IntentClassifier
from ..gemini_client import generate_response

logger = logging.getLogger(__name__)

class GeminiClassifier(IntentClassifier):
    def __init__(self):
        self.valid_intents: Set[str] = {"dining", "announcement", "general"}
        logger.info("GeminiClassifier (One-Pass) initialized")

    async def classify(self, message: str) -> Dict[str, Any]:
        """
        Classifies intent AND extracts date in a single LLM call.
        """
        # Default fallback
        default_response = {"intent": "general", "params": {}}

        if not message or not message.strip():
            return default_response

        # 1. Get context for the LLM (so it knows what "tomorrow" is)
        today = datetime.date.today()
        day_name = today.strftime("%A") # e.g., 'Monday'
        today_str = today.strftime("%Y-%m-%d")

        system_instruction = (
            f"Current System Date: {today_str} ({day_name}).\n"
            "Analyze the user's message and return a JSON object with two keys:\n"
            "1. 'intent': One of ['dining', 'announcement', 'general'].\n"
            "2. 'params': A dictionary of extracted data.\n"
            "   - If intent is 'dining', extract 'date' in 'YYYY-MM-DD' format. "
            "Calculate relative dates (yarın, haftaya salı) based on Current System Date. "
            "If no date specified, use today's date.\n"
            "   - If intent is 'announcement' or 'general', 'params' can be empty {}.\n\n"
            "OUTPUT JSON ONLY. NO MARKDOWN."
        )

        try:
            response_text = await generate_response(
                system_instruction=system_instruction,
                user_query=message,
                context_data="" 
            )

            # Clean cleanup
            cleaned_text = response_text.replace("```json", "").replace("```", "").strip()
            
            # Parse
            data = json.loads(cleaned_text)
            
            # Normalize intent
            intent = data.get("intent", "general").lower()
            params = data.get("params", {})

            if intent not in self.valid_intents:
                intent = "general"

            return {"intent": intent, "params": params}

        except json.JSONDecodeError:
            logger.error(f"JSON Parse Error: {response_text}")
            return default_response
        except Exception as e:
            logger.error(f"Classifier Error: {e}")
            return default_response