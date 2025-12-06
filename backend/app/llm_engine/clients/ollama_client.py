# backend/app/llm_engine/clients/ollama_client.py

import logging
from typing import Optional, Dict, Any
import ollama
from ollama import ResponseError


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

        Raises:
            ResponseError: If Ollama API returns an error
            TimeoutError: If request exceeds timeout
            Exception: For other unexpected errors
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

            # Make synchronous call (Ollama Python SDK doesn't support async natively)
            response = self.client.generate(**request_params)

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

        Returns:
            True if server is healthy, False otherwise
        """
        try:
            # Try to list models as a health check
            self.client.list()
            return True
        except Exception as e:
            logger.error(f"Ollama health check failed: {e}")
            return False

