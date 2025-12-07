"""
Core application configuration
"""
from functools import lru_cache
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings with environment variable support"""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False
    )
    
    # Application
    app_name: str = "AI Design Agent"
    app_version: str = "1.0.0"
    debug: bool = False
    environment: str = "development"
    
    # API
    api_v1_prefix: str = "/api/v1"
    host: str = "0.0.0.0"
    port: int = 8000
    
    # Security
    secret_key: str = "your-secret-key-change-in-production"
    cors_origins: list[str] = ["http://localhost:3000", "http://localhost:8000"]
    
    # Database
    database_url: str = "postgresql+asyncpg://user:password@localhost:5432/aidesign"
    redis_url: str = "redis://localhost:6379/0"
    
    # External APIs
    anthropic_api_key: str = ""
    bria_staging_api_key: str = ""
    bria_prod_api_key: str = ""
    bria_staging_url: str = "https://api-staging.bria.ai/v1"
    bria_prod_url: str = "https://api.bria.ai/v1"
    use_bria_staging: bool = True
    
    # LLM Configuration
    llm_model: str = "claude-sonnet-4-20250514"
    llm_temperature: float = 0.7
    llm_max_tokens: int = 4096
    
    # Image Generation
    max_iterations: int = 5
    default_image_size: str = "1024x1024"
    image_storage_path: str = "./storage/images"
    
    # Celery
    celery_broker_url: str = "redis://localhost:6379/0"
    celery_result_backend: str = "redis://localhost:6379/0"
    
    # Logging
    log_level: str = "INFO"
    log_file: str = "logs/app.log"
    
    # Rate Limiting
    rate_limit_per_minute: int = 60
    
    @property
    def bria_api_key(self) -> str:
        """Get appropriate Bria API key based on environment"""
        return self.bria_staging_api_key if self.use_bria_staging else self.bria_prod_api_key
    
    @property
    def bria_api_url(self) -> str:
        """Get appropriate Bria API URL based on environment"""
        return self.bria_staging_url if self.use_bria_staging else self.bria_prod_url


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()


# Export settings instance
settings = get_settings()
