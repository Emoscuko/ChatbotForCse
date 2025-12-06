# backend/app/llm_engine/classifier.py

import logging
from typing import Optional
from .classifiers.base import IntentClassifier
from .classifiers.ollama_classifier import OllamaClassifier
from .classifiers.fuzzy_classifier import FuzzyClassifier
from .classifiers.hybrid_classifier import HybridClassifier
from .clients.ollama_client import OllamaClient
from app.core.config import settings


logger = logging.getLogger(__name__)


# Singleton instance
_classifier_instance: Optional[IntentClassifier] = None


def get_classifier() -> IntentClassifier:
    """
    Factory function to get the appropriate classifier based on configuration.
    Uses singleton pattern to reuse classifier instances.

    Returns:
        Configured IntentClassifier instance
    """
    global _classifier_instance

    if _classifier_instance is not None:
        return _classifier_instance

    method = settings.CLASSIFICATION_METHOD
    logger.info(f"Initializing classifier with method: {method}")

    if method == "ollama":
        # Pure Ollama classifier
        client = OllamaClient(
            base_url=settings.OLLAMA_BASE_URL,
            model=settings.OLLAMA_MODEL,
            timeout=settings.OLLAMA_TIMEOUT,
            temperature=settings.OLLAMA_TEMPERATURE,
        )
        _classifier_instance = OllamaClassifier(client)
        logger.info("Using OllamaClassifier")

    elif method == "fuzzy":
        # Pure fuzzy matching classifier
        _classifier_instance = FuzzyClassifier(threshold=80)
        logger.info("Using FuzzyClassifier")

    elif method == "hybrid":
        # Hybrid: Ollama with fuzzy fallback
        ollama_client = OllamaClient(
            base_url=settings.OLLAMA_BASE_URL,
            model=settings.OLLAMA_MODEL,
            timeout=settings.OLLAMA_TIMEOUT,
            temperature=settings.OLLAMA_TEMPERATURE,
        )
        ollama_classifier = OllamaClassifier(ollama_client)
        fuzzy_classifier = FuzzyClassifier(threshold=80)
        _classifier_instance = HybridClassifier(
            ollama_classifier=ollama_classifier,
            fuzzy_classifier=fuzzy_classifier,
            ollama_timeout=5.0,
        )
        logger.info("Using HybridClassifier")

    else:
        # Default to fuzzy if invalid method
        logger.warning(
            f"Invalid classification method '{method}', defaulting to fuzzy"
        )
        _classifier_instance = FuzzyClassifier(threshold=80)

    return _classifier_instance


async def decide_intent(message: str) -> str:
    """
    Public API for intent classification.
    Determines intent based on configured classification strategy.

    Args:
        message: The user's message/query.

    Returns:
        'dining', 'announcement', or 'general'.
    """
    classifier = get_classifier()
    return await classifier.classify(message)


def reset_classifier() -> None:
    """
    Reset the classifier singleton.
    Useful for testing or switching strategies at runtime.
    """
    global _classifier_instance
    _classifier_instance = None
    logger.info("Classifier instance reset")
