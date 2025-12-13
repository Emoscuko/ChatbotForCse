# backend/app/llm_engine/clients/ollama_client.py

import asyncio
import functools
import logging
import threading
from concurrent.futures import ThreadPoolExecutor
from typing import Optional, Dict, Any
import ollama
from ollama import ResponseError
from app.core.config import settings

logger = logging.getLogger(__name__)


class OllamaClient:
    """
    Wrapper for Ollama API interactions.
    Handles connection, generation, and error management.
    """

    def __init__(
        self,
        base_url: str = "http://localhost:11434",
        model: str = "qwen2:7b",
        timeout: int = 10,
        temperature: float = 0.3,
    ):
        """
        Initialize Ollama client.

        Args:
            base_url: Ollama server URL
            model: Model name to use
            timeout: Request timeout in seconds
            temperature: Sampling temperature (0.0-1.0)
        """
        self.base_url = base_url
        self.model = model
        self.timeout = timeout
        self.temperature = temperature
        self.client = ollama.Client(host=base_url)
        logger.info(f"OllamaClient initialized with model: {model}")

    async def generate(
        self,
        prompt: str,
        format_schema: Optional[Dict[str, Any]] = None,
        options: Optional[Dict[str, Any]] = None,
    ) -> str:
        """
        Generate text completion using Ollama.
        
        ⚠️ ASYNC FIX: Uses run_in_executor to prevent blocking the Event Loop.
        The Ollama Python SDK is synchronous, so we run it in a thread pool.

        Args:
            prompt: The input prompt
            format_schema: Optional Pydantic model JSON schema for structured output
            options: Optional model parameters

        Returns:
            Generated text response
        """
        # Merge default options with provided options
        default_options = {
            "temperature": self.temperature,
            "num_predict": 128,
        }
        if options:
            default_options.update(options)

        # Prepare request parameters
        request_params = {
            "model": self.model,
            "prompt": prompt,
            "options": default_options,
            "stream": False,
        }

        # Add format schema if provided
        if format_schema:
            request_params["format"] = format_schema

        logger.debug(f"Sending request to Ollama: {self.model}")

        # =====================================================================
        # 🔧 ASYNC FIX: Run blocking call in thread pool
        # =====================================================================
        # The Ollama Python SDK doesn't support async natively, so the call
        # would block FastAPI's Event Loop for 3-5 seconds per request.
        # By using run_in_executor, we offload the blocking call to a thread
        # pool, allowing other requests to be processed concurrently.
        # =====================================================================
        try:
            loop = asyncio.get_running_loop()
            response = await loop.run_in_executor(
                None,  # Use default ThreadPoolExecutor
                functools.partial(self.client.generate, **request_params)
            )

            # Extract response text
            if "response" in response:
                return response["response"]
            else:
                logger.error(f"Unexpected response format: {response}")
                raise ValueError("Invalid response format from Ollama")

        except ResponseError as e:
            logger.error(f"Ollama ResponseError: {e}")
            raise
        except TimeoutError as e:
            logger.error(f"Ollama request timeout: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error in Ollama client: {e}")
            raise

    def check_health(self) -> bool:
        """
        Check if Ollama server is reachable.
        """
        try:
            self.client.list()
            return True
        except Exception as e:
            logger.error(f"Ollama health check failed: {e}")
            return False


# ==============================================================================
# 🔒 THREAD-SAFE LAZY SINGLETON
# ==============================================================================
# We use lazy initialization instead of creating the instance at import time.
# 
# WHY THIS IS BETTER:
# 1. Test Friendly: Unit tests can import this module without connecting to Ollama
# 2. Fail-Safe: Application can start even if Ollama is temporarily unavailable
# 3. Thread-Safe: Double-check locking prevents race conditions
# 4. Configurable: Settings are only read when actually needed
# ==============================================================================

_ollama_client_instance: Optional[OllamaClient] = None
_ollama_client_lock = threading.Lock()


def get_ollama_client() -> OllamaClient:
    """
    Factory function for lazy, thread-safe OllamaClient singleton.
    
    The client is only created on the first call, not at import time.
    This makes the module testable and prevents import-time side effects.
    
    Returns:
        Configured OllamaClient singleton instance
        
    Thread Safety:
        Uses double-check locking pattern to ensure only one instance is created.
    """
    global _ollama_client_instance
    
    # Fast path: if already initialized, return immediately
    if _ollama_client_instance is not None:
        return _ollama_client_instance
    
    # Slow path: acquire lock and initialize
    with _ollama_client_lock:
        # Double-check: another thread might have initialized while we waited
        if _ollama_client_instance is None:
            _ollama_client_instance = OllamaClient(
                base_url=settings.OLLAMA_BASE_URL,
                model=settings.OLLAMA_MODEL,
                timeout=settings.OLLAMA_TIMEOUT,
                temperature=settings.OLLAMA_TEMPERATURE,
            )
    
    return _ollama_client_instance


def reset_ollama_client() -> None:
    """
    Reset the OllamaClient singleton instance.
    Useful for testing or reconfiguration.
    """
    global _ollama_client_instance
    with _ollama_client_lock:
        _ollama_client_instance = None
    logger.info("OllamaClient instance reset")