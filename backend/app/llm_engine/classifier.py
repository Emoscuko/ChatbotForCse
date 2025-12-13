# backend/app/llm_engine/classifier.py

import logging
import threading
from typing import Optional
from .classifiers.base import IntentClassifier
from .classifiers.ollama_classifier import OllamaClassifier
from .classifiers.fuzzy_classifier import FuzzyClassifier
from .classifiers.hybrid_classifier import HybridClassifier
from .clients.ollama_client import get_ollama_client
from app.core.config import settings

logger = logging.getLogger(__name__)

# ==============================================================================
# 🔒 THREAD-SAFE SINGLETON PATTERN
# ==============================================================================
# We use a Lock with double-check locking to prevent race conditions.
# This ensures only ONE classifier instance is created, even under high load.
#
# WHY DOUBLE-CHECK LOCKING?
# 1. First check (without lock): Fast path for the common case
# 2. Lock acquisition: Only needed during initialization
# 3. Second check (with lock): Prevents duplicate creation if two threads
#    passed the first check simultaneously
# ==============================================================================

_classifier_instance: Optional[IntentClassifier] = None
_classifier_lock = threading.Lock()


# ==============================================================================
# 🏭 WHY USE THE FACTORY PATTERN HERE?
# ==============================================================================
# 1. NECESSITY (Runtime Decision): 
#    We don't know which classifier we need until the app starts and reads the 
#    'CLASSIFICATION_METHOD' from the .env file. The Factory handles this 
#    runtime decision logic so the rest of the app doesn't have to check 
#    env variables every time it wants to classify a message.
#
# 2. USEFULNESS (Encapsulation of Complexity):
#    Creating a 'HybridClassifier' is hard. It requires instantiating an 
#    OllamaClassifier AND a FuzzyClassifier first, then wiring them together.
#    Without this Factory, your 'routes/chat.py' would need to know all these 
#    details. If you changed the timeout from 5s to 10s, you'd have to edit 
#    the route file. Here, the complexity is hidden inside 'get_classifier'.
# ==============================================================================

def get_classifier() -> IntentClassifier:
    """
    Factory function to get the appropriate classifier based on configuration.
    Uses singleton pattern with thread-safe lazy initialization.

    Returns:
        Configured IntentClassifier instance
        
    Thread Safety:
        Uses double-check locking pattern to ensure only one instance is created
        even when multiple threads call this function simultaneously.
    """
    global _classifier_instance

    # Fast path: if already initialized, return immediately (no lock needed)
    if _classifier_instance is not None:
        return _classifier_instance

    # Slow path: acquire lock and initialize
    with _classifier_lock:
        # Double-check: another thread might have initialized while we waited
        if _classifier_instance is not None:
            return _classifier_instance

        method = settings.CLASSIFICATION_METHOD
        logger.info(f"Initializing classifier with method: {method}")

        # --- FACTORY LOGIC START ---
        if method == "ollama":
            # USEFULNESS: Dependency Injection is handled here.
            # The route doesn't need to know that OllamaClassifier needs a 'client'.
            _classifier_instance = OllamaClassifier(client=get_ollama_client())
            logger.info("Using OllamaClassifier")

        elif method == "fuzzy":
            # USEFULNESS: Configuration is centralized.
            # If we want to change the threshold to 90, we change it in ONE place here.
            _classifier_instance = FuzzyClassifier(threshold=80)
            logger.info("Using FuzzyClassifier")

        elif method == "hybrid":
            # NECESSITY: Complex Construction.
            # This object cannot be created with a simple constructor call.
            # The Factory assembles the "parts" (primary & fallback) into the final "product".
            
            # 1. Create the sub-strategies
            primary_strategy = OllamaClassifier(client=get_ollama_client())
            fallback_strategy = FuzzyClassifier(threshold=80)
            
            # 2. Compose them into the Hybrid Strategy
            _classifier_instance = HybridClassifier(
                ollama_classifier=primary_strategy,
                fuzzy_classifier=fallback_strategy,
                ollama_timeout=5.0,
            )
            logger.info("Using HybridClassifier")

        else:
            # USEFULNESS: Fail-safe defaults.
            # If the config is broken, the Factory ensures the app doesn't crash
            # but instead returns a safe default (Fuzzy).
            logger.warning(
                f"Invalid classification method '{method}', defaulting to fuzzy"
            )
            _classifier_instance = FuzzyClassifier(threshold=80)
        # --- FACTORY LOGIC END ---

    return _classifier_instance


async def decide_intent(message: str) -> str:
    """
    Public API for intent classification.
    
    WHY THIS IS GOOD DESIGN:
    The client code (this function) relies on the ABSTRACTION (get_classifier),
    not the CONCRETE implementation. It doesn't care if it's getting an 
    Ollama or Fuzzy object, as long as it has a .classify() method.
    """
    classifier = get_classifier()
    return await classifier.classify(message)


def reset_classifier() -> None:
    """
    Reset the classifier singleton instance.
    Thread-safe: uses the same lock as initialization.
    """
    global _classifier_instance
    with _classifier_lock:
        _classifier_instance = None
    logger.info("Classifier instance reset")