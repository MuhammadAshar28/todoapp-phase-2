import os
from typing import Optional

class Settings:
    """Application settings and configuration."""

    # JWT Configuration
    JWT_SECRET: str = os.getenv("JWT_SECRET", "")
    JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "15"))

    # Validate that JWT_SECRET is set
    def __init__(self):
        if not self.JWT_SECRET:
            raise ValueError("JWT_SECRET environment variable is required")

# Create a global settings instance
settings = Settings()