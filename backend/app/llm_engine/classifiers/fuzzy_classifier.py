# backend/app/llm_engine/classifiers/fuzzy_classifier.py

import logging
from typing import List, Tuple
from thefuzz import process
from .base import IntentClassifier


logger = logging.getLogger(__name__)


DINING_KEYWORDS: List[str] = [
    "yemek",
    "menü",
    "çorba",
    "karnım aç",
    "bugün ne var",
    "yemekhane",
    "aciktim",
    "yiycek",
    "tatlı",
    "ana yemek",
]

ANNOUNCEMENT_KEYWORDS: List[str] = [
    "staj",
    "duyuru",
    "sınav",
    "büt",
    "ders",
    "hoca",
    "iptal",
    "program",
    "öğretim üyesi",
    "akademik",
]


class FuzzyClassifier(IntentClassifier):
    """
    Intent classifier using fuzzy string matching.
    Fallback strategy when Ollama is unavailable.
    """

    def __init__(self, threshold: int = 80):
        """
        Initialize fuzzy matching classifier.

        Args:
            threshold: Minimum score for a match (0-100)
        """
        self.threshold = threshold
        self.dining_keywords = DINING_KEYWORDS
        self.announcement_keywords = ANNOUNCEMENT_KEYWORDS
        logger.info(f"FuzzyClassifier initialized with threshold={threshold}")

    def _best_match(self, message: str, keywords: List[str]) -> Tuple[str, int]:
        """
        Find best fuzzy match in keyword list.

        Args:
            message: User message
            keywords: List of keywords to match against

        Returns:
            Tuple of (matched_keyword, score)
        """
        match, score = process.extractOne(message, keywords)
        return match, score

    async def classify(self, message: str) -> str:
        """
        Classify message using fuzzy keyword matching.

        Args:
            message: User's input message

        Returns:
            One of: 'dining', 'announcement', or 'general'
        """
        if not message or not message.strip():
            logger.warning("Empty message received, returning 'general'")
            return "general"

        # Get dining score
        _, dining_score = self._best_match(message, self.dining_keywords)
        logger.debug(f"Dining score: {dining_score}")

        # Get announcement score
        _, announcement_score = self._best_match(message, self.announcement_keywords)
        logger.debug(f"Announcement score: {announcement_score}")

        # Determine intent based on scores
        if dining_score > self.threshold and dining_score >= announcement_score:
            logger.info(f"Classified as 'dining' (score: {dining_score})")
            return "dining"

        if announcement_score > self.threshold and announcement_score > dining_score:
            logger.info(f"Classified as 'announcement' (score: {announcement_score})")
            return "announcement"

        logger.info("No strong match found, classified as 'general'")
        return "general"

