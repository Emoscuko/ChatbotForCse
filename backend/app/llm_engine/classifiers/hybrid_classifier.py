# backend/app/llm_engine/classifiers/hybrid_classifier.py

import logging
import asyncio
from .base import IntentClassifier
from .ollama_classifier import OllamaClassifier
from .fuzzy_classifier import FuzzyClassifier


logger = logging.getLogger(__name__)


class HybridClassifier(IntentClassifier):
    """
    Hybrid intent classifier combining Ollama LLM with fuzzy matching fallback.
    Provides robust classification with automatic fallback on errors.
    """

    def __init__(
        self,
        ollama_classifier: OllamaClassifier,
        fuzzy_classifier: FuzzyClassifier,
        ollama_timeout: float = 5.0,
    ):
        """
        Initialize hybrid classifier.

        Args:
            ollama_classifier: Primary Ollama-based classifier
            fuzzy_classifier: Fallback fuzzy matching classifier
            ollama_timeout: Max time to wait for Ollama response (seconds)
        """
        self.ollama = ollama_classifier
        self.fuzzy = fuzzy_classifier
        self.ollama_timeout = ollama_timeout
        logger.info(
            f"HybridClassifier initialized (timeout={ollama_timeout}s)"
        )

    async def classify(self, message: str) -> str:
        """
        Classify message using Ollama, falling back to fuzzy matching on errors.

        Args:
            message: User's input message

        Returns:
            One of: 'dining', 'announcement', or 'general'
        """
        if not message or not message.strip():
            return "general"

        # Try Ollama first
        try:
            logger.debug("Attempting Ollama classification")
            result = await asyncio.wait_for(
                self.ollama.classify(message),
                timeout=self.ollama_timeout,
            )
            logger.info(f"Ollama classification successful: {result}")
            return result

        except asyncio.TimeoutError:
            logger.warning(
                f"Ollama timeout ({self.ollama_timeout}s), using fuzzy fallback"
            )
            return await self._fallback_classify(message)

        except Exception as e:
            logger.error(f"Ollama classification error: {e}, using fuzzy fallback")
            return await self._fallback_classify(message)

    async def _fallback_classify(self, message: str) -> str:
        """
        Fallback to fuzzy matching classification.

        Args:
            message: User's input message

        Returns:
            Classification result from fuzzy matcher
        """
        try:
            result = await self.fuzzy.classify(message)
            logger.info(f"Fuzzy fallback classification: {result}")
            return result
        except Exception as e:
            logger.error(f"Fuzzy fallback also failed: {e}, returning 'general'")
            return "general"

    def is_ollama_available(self) -> bool:
        """
        Check if Ollama service is available.

        Returns:
            True if Ollama is healthy, False otherwise
        """
        return self.ollama.is_available()

