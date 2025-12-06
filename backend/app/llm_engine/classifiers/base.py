# backend/app/llm_engine/classifiers/base.py

from abc import ABC, abstractmethod


class IntentClassifier(ABC):
    """
    Abstract base class for intent classification strategies.
    Implements the Strategy Pattern for flexible classification methods.
    """

    @abstractmethod
    async def classify(self, message: str) -> str:
        """
        Classifies the user's message into one of the predefined intents.

        Args:
            message: The user's input message to classify.

        Returns:
            One of: 'dining', 'announcement', or 'general'.
        """
        pass

