"""Configuration settings for the application."""
import os
from typing import Optional
from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings."""
    
    # MongoDB
    mongodb_url: str = "mongodb://localhost:27017"
    mongodb_db_name: str = "sme_analytics"
    
    # Security
    secret_key: str = "your-secret-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24  # 24 hours
    
    # File Upload
    max_upload_size: int = 100 * 1024 * 1024  # 100MB
    allowed_file_extensions: list[str] = [".csv", ".pdf", ".xlsx", ".xls"]
    upload_dir: str = "./uploads"  # Maps from UPLOAD_DIR in .env
    
    # Redis (for caching and Celery)
    redis_url: str = "redis://localhost:6379/0"
    
    # Application
    environment: str = "development"
    debug: bool = False
    
    # CORS - stored as string, converted to list via property
    cors_origins: str = "http://localhost:3000"
    
    # Rate Limiting
    rate_limit_per_minute: int = 100
    rate_limit_upload_per_minute: int = 10
    
    @property
    def cors_origins_list(self) -> list[str]:
        """Get CORS origins as a list from comma-separated string."""
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]
    
    class Config:
        env_file = ".env"
        case_sensitive = False
        extra = "ignore"  # Ignore extra fields from .env that don't match model fields


settings = Settings()
