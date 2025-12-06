# backend/app/llm_engine/classifiers/ollama_classifier.py

import logging
import json
from typing import Set
from .base import IntentClassifier
from ..clients.ollama_client import OllamaClient
from ..prompts.classification_prompts import (
    ClassificationResponse,
    CLASSIFICATION_PROMPT,
)


logger = logging.getLogger(__name__)


class OllamaClassifier(IntentClassifier):
    """
    Intent classifier using Ollama LLM with structured output.
    Uses qwen2:7b model for natural language understanding.
    """

    def __init__(self, client: OllamaClient):
        """
        Initialize Ollama-based classifier.

        Args:
            client: Configured OllamaClient instance
        """
        self.client = client
        self.valid_intents: Set[str] = {"dining", "announcement", "general"}
        logger.info("OllamaClassifier initialized")

    async def classify(self, message: str) -> str:
        """
        Classify user message using Ollama LLM.

        Args:
            message: User's input message

        Returns:
            One of: 'dining', 'announcement', or 'general'
        """
        if not message or not message.strip():
            logger.warning("Empty message received, returning 'general'")
            return "general"

        try:
            # Format prompt with user message
            prompt = CLASSIFICATION_PROMPT.format(message=message.strip())

            # Get JSON schema for structured output
            format_schema = ClassificationResponse.model_json_schema()

            # Call Ollama with structured output
            logger.debug(f"Classifying message: {message[:50]}...")
            response = await self.client.generate(
                prompt=prompt,
                format_schema=format_schema,
            )

            # Parse JSON response
            try:
                response_data = json.loads(response)
                intent = response_data.get("intent", "general").lower()

                # Validate intent
                if intent in self.valid_intents:
                    logger.info(f"Classified as '{intent}' (confidence: {response_data.get('confidence', 'unknown')})")
                    return intent
                else:
                    logger.warning(
                        f"Invalid intent '{intent}' received, defaulting to 'general'"
                    )
                    return "general"

            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse Ollama response as JSON: {e}")
                logger.debug(f"Raw response: {response}")
                
                # Fallback: try to extract intent from text
                response_lower = response.lower()
                for intent in self.valid_intents:
                    if intent in response_lower:
                        logger.info(f"Extracted intent '{intent}' from text fallback")
                        return intent
                
                return "general"

        except TimeoutError:
            logger.error("Ollama request timeout")
            raise
        except Exception as e:
            logger.error(f"Error in OllamaClassifier: {e}")
            raise

    def is_available(self) -> bool:
        """
        Check if Ollama service is available.

        Returns:
            True if Ollama is reachable, False otherwise
        """
        return self.client.check_health()

