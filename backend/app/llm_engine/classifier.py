import logging
from typing import Optional, Dict, Any
from .classifiers.base import IntentClassifier
from .classifiers.gemini_classifier import GeminiClassifier

logger = logging.getLogger(__name__)

_classifier_instance: Optional[IntentClassifier] = None

def get_classifier() -> IntentClassifier:
    global _classifier_instance
    if _classifier_instance is None:
        # Always use Gemini for this smart implementation
        _classifier_instance = GeminiClassifier()
    return _classifier_instance

async def decide_intent(message: str) -> Dict[str, Any]:
    """
    Returns: { 'intent': str, 'params': dict }
    """
    classifier = get_classifier()
    return await classifier.classify(message)