"""
Global configuration settings for the AI Assistant.
"""

import os
from pathlib import Path
from typing import Optional
from pydantic_settings import BaseSettings
from enum import Enum

class Environment(str, Enum):
    """Environment types."""
    DEVELOPMENT = "development"
    PRODUCTION = "production"
    TESTING = "testing"

class Mode(str, Enum):
    """Operating modes."""
    ONLINE = "online"
    OFFLINE = "offline"

class Platform(str, Enum):
    """Supported platforms."""
    WINDOWS = "windows"
    LINUX = "linux"
    MACOS = "macos"

class Settings(BaseSettings):
    """Application settings."""
    
    # Core settings
    APP_NAME: str = "Jonee"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: Environment = Environment.DEVELOPMENT
    DEBUG: bool = True
    
    # Mode and Platform
    DEFAULT_MODE: Mode = Mode.OFFLINE
    CURRENT_PLATFORM: Platform = Platform.WINDOWS
    
    # API Settings
    API_HOST: str = "127.0.0.1"
    API_PORT: int = 8000
    API_RELOAD: bool = True
    
    # Database Settings
    DATABASE_URL: str = "sqlite:///./databases/assistant.db"
    DATABASE_ECHO: bool = False
    
    # Speech Settings
    LANGUAGE_CODE: str = "en-IN"
    SUPPORTED_LANGUAGES: list[str] = ["hi", "en", "hi-en"]
    TTS_MODEL: str = "tts_models/en/ljspeech/tacotron2-DDC"
    STT_OFFLINE_MODEL: str = "vosk"
    
    # ML Settings
    ML_MODEL_PATH: str = "./models/trained"
    LEARNING_ENABLED: bool = True
    
    # Security Settings
    SECRET_KEY: str = "dev-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Logging Settings
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "./logs/assistant.log"
    
    # UI Settings
    UI_THEME: str = "cyberpunk"
    UI_WIDTH: int = 1200
    UI_HEIGHT: int = 800
    
    # Features
    ENABLE_SYSTEM_AUTOMATION: bool = True
    ENABLE_LEARNING: bool = True
    ENABLE_CLOUD_INTEGRATION: bool = True
    
    class Config:
        """Pydantic config."""
        env_file = ".env"
        case_sensitive = True
    
    @property
    def project_root(self) -> Path:
        """Get project root directory."""
        return Path(__file__).parent.parent
    
    @property
    def database_path(self) -> Path:
        """Get database path."""
        return self.project_root / "databases"
    
    @property
    def models_path(self) -> Path:
        """Get models path."""
        return self.project_root / "models"
    
    @property
    def logs_path(self) -> Path:
        """Get logs path."""
        return self.project_root / "logs"

# Create global settings instance
settings = Settings()

# Ensure required directories exist
for directory in [settings.database_path, settings.models_path, settings.logs_path]:
    directory.mkdir(parents=True, exist_ok=True)
