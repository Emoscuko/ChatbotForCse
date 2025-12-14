import os
import logging
import json
import io
from typing import Dict, List, Any
from PIL import Image  # Required for handling images in memory
from google import genai
from google.genai import types
from dotenv import load_dotenv

# Load env explicitly to ensure GEMINI_API_KEY is available
load_dotenv()

logger = logging.getLogger(__name__)

class PipelineLLM:
    """
    Wrapper class for Google Gemini API interactions.
    Handles text generation and vision capabilities (image-to-json).
    """
    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY is missing in .env")
            
        # Initialize the Google GenAI client
        self.client = genai.Client(api_key=api_key)
        # Using the Flash model for speed and cost-efficiency
        self.model_name = "gemini-2.5-flash"

    def generate_summary(self, text: str) -> str:
        """
        Synchronous text-to-text summary.
        Used if we want to summarize long announcement bodies.
        """
        if not text:
            return ""

        prompt = f"""
        System: You are a university assistant. Summarize this for students in 1 sentence.
        User: {text[:3000]}
        """

        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt
            )
            return response.text.strip()
        except Exception as e:
            logger.error(f"Pipeline LLM Error: {e}")
            return "Summary unavailable."

    def extract_menu_from_image(self, image_bytes: bytes) -> List[Dict[str, Any]]:
        """
        Main orchestrator for the menu extraction task.
        Takes raw image bytes -> Preprocesses -> Queries Model -> Parses JSON.
        
        Args:
            image_bytes (bytes): Raw binary data of the image file.
            
        Returns:
            List[Dict]: A list of menu items or empty list on failure.
        """
        if not image_bytes:
            return []

        try:
            image = self._preprocess_image(image_bytes)
            prompt = self._get_menu_prompt()
            raw_response = self._query_gemini(image, prompt)
            menu_data = self._parse_json_response(raw_response)
            
            return menu_data

        except Exception as e:
            logger.error(f"❌ Menu Extraction Process Error: {e}")
            return []

    def _preprocess_image(self, image_bytes: bytes) -> Image.Image:
        """
        Converts raw bytes into a PIL Image object.
        Gemini client requires a PIL Image object for vision tasks.
        """
        return Image.open(io.BytesIO(image_bytes))

    def _get_menu_prompt(self) -> str:
        """
        Returns the specific system prompt for menu extraction.
        Detailed instructions help the LLM output strictly formatted JSON.
        """
        return """
        Analyze this image of a weekly dining menu.
        Extract the menu items for each day into a strict JSON format.
        
        Return a LIST of objects. Each object must have these keys:
        - "date": String (Format: YYYY-MM-DD). If year is missing, assume current year.
        - "day": String (e.g., "Pazartesi", "Salı")
        - "soup": String (The soup of the day)
        - "main_dish": String (The main course)
        - "side_dish": String (Rice, pasta, etc.)
        - "other": String (Dessert, yogurt, fruit, etc.)
        - "calories": Integer (Only if visible numbers like '850 cal' exist, otherwise null)

        IMPORTANT: 
        1. Return ONLY the raw JSON string. Do not use markdown code blocks (```json).
        2. If a day is not readable, skip it.
        3. Only first letter of the food name should be uppercase.
        """

    def _query_gemini(self, image: Image.Image, prompt: str) -> str:
        """
        Sends the image and prompt to the Gemini model and returns the text response.
        """
        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=[prompt, image]
            )
            return response.text
        except Exception as e:
            logger.error(f"❌ Gemini API Call Failed: {e}")
            raise  # Re-raise exception so the calling method knows it failed

    def _parse_json_response(self, raw_text: str) -> List[Dict[str, Any]]:
        """
        Cleans Markdown formatting and parses the string into a Python list.
        LLMs often wrap code in ```json ... ``` blocks, which breaks json.loads().
        """
        try:
            # Clean up markdown code blocks if present
            clean_text = raw_text.replace("```json", "").replace("```", "").strip()
            return json.loads(clean_text)
        except json.JSONDecodeError:
            logger.error(f"❌ Failed to decode JSON. Raw text received: {raw_text[:100]}...")
            return []