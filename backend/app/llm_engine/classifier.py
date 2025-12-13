# backend/app/llm_engine/classifier.py
# ==============================================================================
# 🏭 CLASSIFIER FACTORY with SINGLETON CACHING
# ==============================================================================
# This module combines Factory and Singleton patterns:
# - Factory: Determines WHICH classifier to create based on configuration
# - Singleton: Caches the instance to avoid expensive re-initialization
#
# OCP COMPLIANT: Uses Dictionary Map instead of if-elif chains
# ==============================================================================

import logging
import threading
from typing import Optional, Callable
from .classifiers.base import IntentClassifier
from .classifiers.ollama_classifier import OllamaClassifier
from .classifiers.fuzzy_classifier import FuzzyClassifier
from .classifiers.hybrid_classifier import HybridClassifier
from .clients.ollama_client import get_ollama_client
from app.core.config import settings

logger = logging.getLogger(__name__)

# ==============================================================================
# 🔒 THREAD-SAFE SINGLETON STATE
# ==============================================================================
_classifier_instance: Optional[IntentClassifier] = None
_classifier_lock = threading.Lock()


# ==============================================================================
# 🏭 FACTORY FUNCTIONS (One per classifier type)
# ==============================================================================
# Each function encapsulates the construction logic for its classifier.
# This makes adding new classifiers trivial: just add a function + map entry.
# ==============================================================================

def _create_ollama_classifier() -> IntentClassifier:
    """
    Factory function for OllamaClassifier.
    Handles dependency injection of the Ollama client.
    """
    logger.info("Creating OllamaClassifier")
    return OllamaClassifier(client=get_ollama_client())


def _create_fuzzy_classifier() -> IntentClassifier:
    """
    Factory function for FuzzyClassifier.
    Uses threshold from settings.
    """
    logger.info(f"Creating FuzzyClassifier with threshold={settings.FUZZY_THRESHOLD}")
    return FuzzyClassifier(threshold=settings.FUZZY_THRESHOLD)


def _create_hybrid_classifier() -> IntentClassifier:
    """
    Factory function for HybridClassifier.
    Composes Ollama (primary) + Fuzzy (fallback) into a single strategy.
    """
    logger.info("Creating HybridClassifier")
    primary = OllamaClassifier(client=get_ollama_client())
    fallback = FuzzyClassifier(threshold=settings.FUZZY_THRESHOLD)
    return HybridClassifier(
        ollama_classifier=primary,
        fuzzy_classifier=fallback,
        ollama_timeout=5.0,
    )


# ==============================================================================
# 📋 CLASSIFIER REGISTRY (OCP-Compliant Map)
# ==============================================================================
# To add a new classifier:
#   1. Create a factory function above
#   2. Add an entry to this map
# No modification of get_classifier() needed!
# ==============================================================================
CLASSIFIER_MAP: dict[str, Callable[[], IntentClassifier]] = {
    "ollama": _create_ollama_classifier,
    "fuzzy": _create_fuzzy_classifier,
    "hybrid": _create_hybrid_classifier,
}


# ==============================================================================
# 🏭 MAIN FACTORY + SINGLETON ACCESSOR
# ==============================================================================
def get_classifier() -> IntentClassifier:
    """
    Get the appropriate classifier based on configuration.
    Uses singleton pattern with thread-safe lazy initialization.

    OCP Compliance:
        Uses CLASSIFIER_MAP instead of if-elif chains.
        Adding new classifiers only requires:
        1. A factory function
        2. A map entry
        
    Returns:
        Configured IntentClassifier instance (cached)
        
    Thread Safety:
        Uses double-check locking pattern.
    """
    global _classifier_instance

    # Fast path: already initialized
    if _classifier_instance is not None:
        return _classifier_instance

    # Slow path: acquire lock and initialize
    with _classifier_lock:
        # Double-check after acquiring lock
        if _classifier_instance is not None:
            return _classifier_instance

        method = settings.CLASSIFICATION_METHOD
        logger.info(f"Initializing classifier with method: {method}")

        # =====================================================================
        # 🎯 OCP-COMPLIANT FACTORY SELECTION
        # =====================================================================
        # Look up factory function in map; default to fuzzy if unknown
        factory_fn = CLASSIFIER_MAP.get(method)
        
        if factory_fn is None:
            logger.warning(
                f"Unknown classification method '{method}', defaulting to 'fuzzy'"
            )
            factory_fn = _create_fuzzy_classifier
        
        _classifier_instance = factory_fn()

    return _classifier_instance


async def decide_intent(message: str) -> str:
    """
    Public API for intent classification.
    
    This function depends on the ABSTRACTION (get_classifier),
    not any specific classifier implementation. It works with
    Ollama, Fuzzy, or Hybrid transparently.
    """
    classifier = get_classifier()
    return await classifier.classify(message)


def reset_classifier() -> None:
    """
    Reset the classifier singleton instance.
    Thread-safe: uses the same lock as initialization.
    
    Useful for:
        - Testing (inject mock classifiers)
        - Runtime reconfiguration
    """
    global _classifier_instance
    with _classifier_lock:
        _classifier_instance = None
    logger.info("Classifier instance reset")