from abc import ABC, abstractmethod
from typing import Dict, Any

class IntentClassifier(ABC):
    @abstractmethod
    async def classify(self, message: str) -> Dict[str, Any]:
        """
        Returns a dictionary containing:
        - 'intent': str ('dining', 'announcement', 'general')
        - 'params': dict (extracted entities like 'date')
        """
        pass