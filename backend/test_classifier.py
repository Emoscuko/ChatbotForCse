# backend/test_classifier.py

"""
Test script for the new Ollama-based intent classification system.
Run this to verify the classifier works correctly before deploying.
"""

import asyncio
import logging
from app.llm_engine.classifier import decide_intent, get_classifier, reset_classifier
from app.core.config import settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# Test cases with expected results
TEST_CASES = [
    # Dining category tests
    ("bugün yemekte ne var?", "dining"),
    ("çorba ne?", "dining"),
    ("karnım çok aç ne yiyebilirim", "dining"),
    ("yemekhane menüsü", "dining"),
    ("bugün ne yiyeceğiz", "dining"),
    ("tatlı ne", "dining"),
    
    # Announcement category tests
    ("staj duyurusu var mı?", "announcement"),
    ("sınav tarihleri ne zaman", "announcement"),
    ("ders programı değişti mi", "announcement"),
    ("hoca kim", "announcement"),
    ("büt sınavı ne zaman", "announcement"),
    ("iptal olan dersler", "announcement"),
    
    # General category tests
    ("merhaba nasılsın", "general"),
    ("teşekkürler", "general"),
    ("günaydın", "general"),
    ("hava nasıl bugün", "general"),
    ("selam", "general"),
]


async def test_single_message(message: str, expected: str) -> bool:
    """Test a single message classification."""
    try:
        result = await decide_intent(message)
        success = result == expected
        
        status = "✓" if success else "✗"
        logger.info(
            f"{status} Message: '{message}' | "
            f"Expected: {expected} | Got: {result}"
        )
        return success
    except Exception as e:
        logger.error(f"✗ Error classifying '{message}': {e}")
        return False


async def run_tests():
    """Run all test cases."""
    logger.info("=" * 80)
    logger.info(f"Starting Intent Classifier Tests")
    logger.info(f"Classification Method: {settings.CLASSIFICATION_METHOD}")
    logger.info(f"Ollama Model: {settings.OLLAMA_MODEL}")
    logger.info("=" * 80)
    
    # Check classifier availability
    classifier = get_classifier()
    logger.info(f"Using classifier: {classifier.__class__.__name__}")
    
    # Check if Ollama is available (for hybrid/ollama modes)
    if hasattr(classifier, 'is_ollama_available'):
        ollama_available = classifier.is_ollama_available()
        logger.info(f"Ollama service available: {ollama_available}")
        if not ollama_available:
            logger.warning(
                "⚠ Ollama service not available! "
                "Hybrid mode will fallback to fuzzy matching."
            )
    
    logger.info("=" * 80)
    logger.info("Running test cases...")
    logger.info("=" * 80)
    
    # Run tests
    results = []
    for message, expected in TEST_CASES:
        success = await test_single_message(message, expected)
        results.append(success)
        # Small delay between tests
        await asyncio.sleep(0.1)
    
    # Calculate statistics
    total = len(results)
    passed = sum(results)
    failed = total - passed
    accuracy = (passed / total) * 100
    
    logger.info("=" * 80)
    logger.info("Test Results Summary:")
    logger.info(f"  Total Tests: {total}")
    logger.info(f"  Passed: {passed} ✓")
    logger.info(f"  Failed: {failed} ✗")
    logger.info(f"  Accuracy: {accuracy:.1f}%")
    logger.info("=" * 80)
    
    if accuracy == 100:
        logger.info("🎉 Perfect! All tests passed!")
    elif accuracy >= 80:
        logger.info("👍 Good! Most tests passed.")
    else:
        logger.warning("⚠ Warning: Low accuracy. Please review the classifier.")
    
    return accuracy


async def interactive_mode():
    """Interactive mode for manual testing."""
    logger.info("=" * 80)
    logger.info("Interactive Mode - Type 'quit' to exit")
    logger.info("=" * 80)
    
    while True:
        try:
            user_input = input("\nEnter message to classify: ").strip()
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                logger.info("Exiting interactive mode...")
                break
            
            if not user_input:
                continue
            
            result = await decide_intent(user_input)
            logger.info(f"Classification: {result}")
            
        except KeyboardInterrupt:
            logger.info("\nExiting interactive mode...")
            break
        except Exception as e:
            logger.error(f"Error: {e}")


async def main():
    """Main test runner."""
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "interactive":
        await interactive_mode()
    else:
        accuracy = await run_tests()
        
        # Ask if user wants to try interactive mode
        print("\n" + "=" * 80)
        response = input("Would you like to test interactively? (y/n): ").strip().lower()
        if response in ['y', 'yes']:
            await interactive_mode()


if __name__ == "__main__":
    asyncio.run(main())

