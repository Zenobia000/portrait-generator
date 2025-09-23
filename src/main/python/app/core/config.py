"""
Application configuration
"""

from typing import List, Optional
from pydantic_settings import BaseSettings
from pydantic import Field, validator
import os
from pathlib import Path

# Get the project root directory
BASE_DIR = Path(__file__).resolve().parent.parent.parent

class Settings(BaseSettings):
    """Application settings"""

    # Environment
    ENVIRONMENT: str = Field(default="development", env="ENVIRONMENT")
    DEBUG: bool = Field(default=True, env="DEBUG")

    # API Settings
    API_V1_PREFIX: str = "/api/v1"
    PROJECT_NAME: str = "Portrait Generator"
    VERSION: str = "1.0.0"
    SERVER_URL: str = Field(default="http://localhost:8000", env="SERVER_URL")

    # Security
    SECRET_KEY: str = Field(
        default="your-super-secret-key-change-in-production",
        env="SECRET_KEY"
    )
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=60 * 24 * 7, env="ACCESS_TOKEN_EXPIRE_MINUTES")  # 7 days
    ALGORITHM: str = "HS256"

    # CORS
    ALLOWED_ORIGINS: List[str] = Field(
        default=["http://localhost:3000", "http://localhost:3001", "http://localhost:3002", "http://localhost:5173", "http://127.0.0.1:3000"],
        env="ALLOWED_ORIGINS"
    )
    ALLOWED_HOSTS: List[str] = Field(
        default=["localhost", "127.0.0.1", "0.0.0.0"],
        env="ALLOWED_HOSTS"
    )

    # Database
    DATABASE_URL: Optional[str] = Field(default=None, env="DATABASE_URL")

    # Redis
    REDIS_URL: str = Field(default="redis://localhost:6379/0", env="REDIS_URL")

    # File Upload
    MAX_UPLOAD_SIZE: int = Field(default=10 * 1024 * 1024, env="MAX_UPLOAD_SIZE")  # 10MB
    UPLOAD_PATH: Path = Field(default=BASE_DIR / "uploads", env="UPLOAD_PATH")
    ALLOWED_EXTENSIONS: List[str] = Field(
        default=["jpg", "jpeg", "png", "webp"],
        env="ALLOWED_EXTENSIONS"
    )
    MIN_IMAGE_SIZE: tuple = (512, 512)
    MAX_IMAGE_SIZE: tuple = (4096, 4096)

    # Gemini API
    GEMINI_API_KEY: str = Field(default="", env="GEMINI_API_KEY")
    GEMINI_MODEL: str = Field(default="gemini-1.5-pro-vision", env="GEMINI_MODEL")
    GEMINI_TEMPERATURE: float = Field(default=0.7, env="GEMINI_TEMPERATURE")
    GEMINI_TOP_K: int = Field(default=40, env="GEMINI_TOP_K")
    GEMINI_TOP_P: float = Field(default=0.95, env="GEMINI_TOP_P")
    GEMINI_MAX_OUTPUT_TOKENS: int = Field(default=2048, env="GEMINI_MAX_OUTPUT_TOKENS")

    # Generation Settings
    GENERATION_TIMEOUT: int = Field(default=30, env="GENERATION_TIMEOUT")  # seconds
    MAX_CONCURRENT_GENERATIONS: int = Field(default=10, env="MAX_CONCURRENT_GENERATIONS")
    CACHE_TTL: int = Field(default=3600, env="CACHE_TTL")  # 1 hour

    # Rate Limiting
    RATE_LIMIT_REQUESTS: int = Field(default=100, env="RATE_LIMIT_REQUESTS")
    RATE_LIMIT_WINDOW: int = Field(default=60, env="RATE_LIMIT_WINDOW")  # seconds

    # Monitoring
    SENTRY_DSN: Optional[str] = Field(default=None, env="SENTRY_DSN")
    LOG_LEVEL: str = Field(default="INFO", env="LOG_LEVEL")

    # Output Settings
    OUTPUT_PATH: Path = Field(default=BASE_DIR / "output", env="OUTPUT_PATH")
    OUTPUT_QUALITY: int = Field(default=95, env="OUTPUT_QUALITY")  # JPEG quality (1-100)
    OUTPUT_FORMAT: str = Field(default="JPEG", env="OUTPUT_FORMAT")

    @validator("UPLOAD_PATH", "OUTPUT_PATH", pre=True)
    def create_directory(cls, v):
        """Create directory if it doesn't exist"""
        if isinstance(v, str):
            v = Path(v)
        v.mkdir(parents=True, exist_ok=True)
        return v

    @validator("ALLOWED_ORIGINS", pre=True)
    def parse_cors_origins(cls, v):
        """Parse CORS origins from string or list"""
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",")]
        return v

    @validator("ALLOWED_HOSTS", pre=True)
    def parse_allowed_hosts(cls, v):
        """Parse allowed hosts from string or list"""
        if isinstance(v, str):
            return [host.strip() for host in v.split(",")]
        return v

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True

# Create settings instance
settings = Settings()

# Create required directories
settings.UPLOAD_PATH.mkdir(parents=True, exist_ok=True)
settings.OUTPUT_PATH.mkdir(parents=True, exist_ok=True)