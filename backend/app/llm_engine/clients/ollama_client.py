# backend/app/llm_engine/clients/ollama_client.py

import asyncio
import functools
import logging
from typing import Optional, Dict, Any
import ollama
from ollama import ResponseError
from app.core.config import settings  # <--- IMPORT SETTINGS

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

        Args:
            prompt: The input prompt
            format_schema: Optional Pydantic model JSON schema for structured output
            options: Optional model parameters

        Returns:
            Generated text response
        """
        try:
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

            # Wrap synchronous Ollama SDK call in run_in_executor to avoid blocking the event loop
            loop = asyncio.get_running_loop()
            response = await loop.run_in_executor(
                None,
                functools.partial(self.client.generate, **request_params),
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


# --- SINGLETON INSTANCE ---
# We create a shared instance here using the global settings.
# This ensures we don't re-read config or re-initialize the library repeatedly.
ollama_client = OllamaClient(
    base_url=settings.OLLAMA_BASE_URL,
    model=settings.OLLAMA_MODEL,
    timeout=settings.OLLAMA_TIMEOUT,
    temperature=settings.OLLAMA_TEMPERATURE,
)