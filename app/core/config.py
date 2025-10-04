"""
Application configuration using Pydantic Settings.
Follows Single Responsibility Principle.
"""
from typing import List, Union
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Main application settings."""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    # Application
    app_name: str = "Fur Shop API"
    app_version: str = "1.0.0"
    debug: bool = False
    environment: str = "production"
    
    # Database
    database_url: str
    
    # Redis
    redis_url: str = "redis://localhost:6379/0"
    
    # Security
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7
    
    # CORS
    allowed_origins: Union[str, List[str]] = "http://localhost:3000"
    
    @field_validator("allowed_origins", mode="after")
    @classmethod
    def parse_origins(cls, v):
        if isinstance(v, str):
            # Handle empty string case
            if not v.strip():
                return []
            return [origin.strip() for origin in v.split(",") if origin.strip()]
        elif isinstance(v, list):
            return v
        return []
    
    # OAuth - VK
    vk_client_id: str = ""
    vk_client_secret: str = ""
    vk_redirect_uri: str = "http://localhost:8000/api/v1/auth/vk/callback"
    
    # OAuth - Yandex
    yandex_client_id: str = ""
    yandex_client_secret: str = ""
    yandex_redirect_uri: str = "http://localhost:8000/api/v1/auth/yandex/callback"
    
    # DaData
    dadata_api_key: str = ""
    dadata_secret_key: str = ""
    
    # YooKassa
    yookassa_shop_id: str = ""
    yookassa_secret_key: str = ""
    
    # GigaChat
    gigachat_authorization_key: str = ""
    gigachat_model: str = "GigaChat-Lite"
    
    # SMTP
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    smtp_from: str = "noreply@furshop.ru"
    
    # Media
    media_root: str = "/app/media"
    max_upload_size: int = 5242880  # 5MB
    
    # Pagination
    default_page_size: int = 20
    max_page_size: int = 100
    
    # Cache TTL (seconds)
    cache_ttl_short: int = 300  # 5 minutes
    cache_ttl_medium: int = 1800  # 30 minutes
    cache_ttl_long: int = 3600  # 1 hour


settings = Settings()