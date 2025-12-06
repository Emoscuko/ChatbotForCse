from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Literal

class Settings(BaseSettings):
    PROJECT_NAME: str = "FastAPI Project"
    MONGO_CONNECTION_STRING: str
    MONGO_DB_NAME: str
    GEMINI_API_KEY: str
    
    # Ollama Configuration
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "qwen2:7b"
    OLLAMA_TIMEOUT: int = 10
    OLLAMA_TEMPERATURE: float = 0.3
    
    # Classification Strategy
    CLASSIFICATION_METHOD: Literal["ollama", "fuzzy", "hybrid"] = "hybrid"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_ignore_empty=True,
        extra="ignore"
    )

settings = Settings()
