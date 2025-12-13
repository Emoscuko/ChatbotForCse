from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Literal
from pathlib import Path

# Get the root project directory (3 levels up from this file)
ROOT_DIR = Path(__file__).parent.parent.parent.parent
ENV_FILE = ROOT_DIR / ".env"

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
    
    # Fuzzy Classifier Configuration
    FUZZY_THRESHOLD: int = 80  # Match threshold for fuzzy string matching (0-100)

    model_config = SettingsConfigDict(
        env_file=str(ENV_FILE),
        env_ignore_empty=True,
        extra="ignore"
    )

settings = Settings()
