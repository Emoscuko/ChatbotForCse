# backend/app/llm_engine/classifier.py
aa
import logging
from typing import Optional
from .classifiers.base import IntentClassifier
from .classifiers.ollama_classifier import OllamaClassifier
from .classifiers.fuzzy_classifier import FuzzyClassifier
from .classifiers.hybrid_classifier import HybridClassifier

# Import the Singleton Client instance
from .clients.ollama_client import ollama_client 

from app.core.config import settings


logger = logging.getLogger(__name__)


# Singleton instance for the Strategy (Classifier)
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
        # We inject the singleton client here
        _classifier_instance = OllamaClassifier(client=ollama_client)
        logger.info("Using OllamaClassifier")

    elif method == "fuzzy":
        # Pure fuzzy matching classifier
        _classifier_instance = FuzzyClassifier(threshold=80)
        logger.info("Using FuzzyClassifier")

    elif method == "hybrid":
        # Hybrid: Ollama with fuzzy fallback
        
        # 1. Create the sub-strategies
        # We reuse the SAME singleton client, saving resources.
        primary_strategy = OllamaClassifier(client=ollama_client)
        fallback_strategy = FuzzyClassifier(threshold=80)
        
        # 2. Compose them into the Hybrid Strategy
        _classifier_instance = HybridClassifier(
            ollama_classifier=primary_strategy,
            fuzzy_classifier=fallback_strategy,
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