from pydantic_settings import BaseSettings
from cryptography.fernet import Fernet
import os


def get_encryption_key() -> str:
    """Generate or retrieve encryption key"""
    key = os.getenv("encryption_key")
    if not key:
        key = Fernet.generate_key().decode()
    return key


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://ztp:ztp_dev_password@localhost:5432/ztp"
    secret_key: str = "dev-secret-change-in-prod"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    debug: bool = False
    cors_origins: list[str] = ["*"]
    encryption_key: str = Fernet.generate_key().decode()

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
