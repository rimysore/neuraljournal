"""
Configuration management for NeuralJournal.
Loads settings from environment variables.
"""
from pydantic_settings import BaseSettings
from typing import List
import os
from pathlib import Path


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Application
    APP_NAME: str = "NeuralJournal"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = True
    ENVIRONMENT: str = "development"
    LOG_LEVEL: str = "INFO"
    
    # API Configuration
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    API_RELOAD: bool = True
    
    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:8501",
        "http://localhost:3000",
        "http://127.0.0.1:8501"
    ]
    
    # LLM Configuration (Groq)
    GROQ_API_KEY: str
    GROQ_MODEL: str = "llama-3.1-70b-versatile"
    
    # Embeddings
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    EMBEDDING_DIMENSION: int = 384
    CHUNK_SIZE: int = 1000
    CHUNK_OVERLAP: int = 200
    
    # RAG Configuration
    TOP_K_RESULTS: int = 5
    SIMILARITY_THRESHOLD: float = 0.3
    
    # Agent Configuration
    AGENT_TEMPERATURE: float = 0.7
    AGENT_MAX_TOKENS: int = 2000
    AGENT_VERBOSE: bool = False
    
    # Database Paths
    CHROMA_PERSIST_DIRECTORY: str = "./data/chroma"
    CHROMA_COLLECTION_NAME: str = "neuraljournal_memory"
    SQLITE_DB_PATH: str = "./data/neuraljournal.db"
    
    # Storage
    UPLOAD_DIRECTORY: str = "./data/uploads"
    MAX_UPLOAD_SIZE_MB: int = 50
    
    # Google APIs (Optional)
    GOOGLE_CLIENT_ID: str = ""
    GOOGLE_CLIENT_SECRET: str = ""
    GOOGLE_REDIRECT_URI: str = "http://localhost:8501/oauth2callback"
    GMAIL_MAX_RESULTS: int = 100
    GMAIL_SYNC_DAYS: int = 30
    CALENDAR_SYNC_DAYS_PAST: int = 30
    CALENDAR_SYNC_DAYS_FUTURE: int = 90
    
    # GitHub (Optional)
    GITHUB_TOKEN: str = ""
    GITHUB_USERNAME: str = ""
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    APP_PASSWORD: str = ""
    
    # Logging
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    LOG_FILE: str = "./logs/neuraljournal.log"
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 60
    
    # Analytics (Optional)
    MIXPANEL_TOKEN: str = ""
    ENABLE_ANALYTICS: bool = False
    
    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "ignore"
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Create necessary directories
        self._create_directories()
    
    def _create_directories(self):
        """Create necessary directories if they don't exist."""
        directories = [
            Path(self.CHROMA_PERSIST_DIRECTORY),
            Path(self.UPLOAD_DIRECTORY),
            Path(self.LOG_FILE).parent,
            Path(self.SQLITE_DB_PATH).parent
        ]
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
    
    @property
    def max_upload_size_bytes(self) -> int:
        """Convert max upload size from MB to bytes."""
        return self.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    
    @property
    def is_production(self) -> bool:
        """Check if running in production environment."""
        return self.ENVIRONMENT.lower() == "production"
    
    @property
    def has_google_credentials(self) -> bool:
        """Check if Google API credentials are configured."""
        return bool(self.GOOGLE_CLIENT_ID and self.GOOGLE_CLIENT_SECRET)
    
    @property
    def has_github_token(self) -> bool:
        """Check if GitHub token is configured."""
        return bool(self.GITHUB_TOKEN)


# Global settings instance
settings = Settings()
