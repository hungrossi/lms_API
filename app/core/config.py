from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings from environment variables."""
    
    DATABASE_URL: str
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    DEBUG: bool = False
    
    # CORS configuration for production
    ALLOWED_ORIGINS: str = "http://localhost:3000"
    
    # Logging configuration
    LOG_LEVEL: str = "INFO"
    LOG_DIR: Optional[str] = None
    
    class Config:
        env_file = ".env"


settings = Settings()
