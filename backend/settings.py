from functools import lru_cache
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    # ==================================================
    # APP
    # ==================================================
    APP_NAME: str = "Asset Management Backend"
    ENV: str = Field(default="development", description="development | staging | production")
    DEBUG: bool = True

    # ==================================================
    # DATABASE
    # ==================================================
    DB_HOST: str = "10.222.7.1"
    DB_PORT: int = 5432
    DB_NAME: str = "iot"
    DB_USER: str = "baopt"
    DB_PASSWORD: str = "Vbd2025"

    DB_ECHO: bool = False

    @property
    def DATABASE_URL(self) -> str:
        """
        SQLAlchemy connection string
        """
        return (
            f"postgresql+psycopg2://{self.DB_USER}:"
            f"{self.DB_PASSWORD}@{self.DB_HOST}:"
            f"{self.DB_PORT}/{self.DB_NAME}"
        )

    # ==================================================
    # SECURITY / JWT
    # ==================================================
    JWT_SECRET_KEY: str = "Vbd@2025"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 1 day

    # ==================================================
    # CORS
    # ==================================================
    CORS_ALLOW_ORIGINS: list[str] = ["*"]
    CORS_ALLOW_CREDENTIALS: bool = True
    CORS_ALLOW_METHODS: list[str] = ["*"]
    CORS_ALLOW_HEADERS: list[str] = ["*"]

    # ==================================================
    # TELEMETRY / AGENT
    # ==================================================
    TELEMETRY_API_KEY: str | None = None
    TELEMETRY_HEARTBEAT_INTERVAL: int = 60  # seconds

    # ==================================================
    # FILE / MEDIA
    # ==================================================
    MEDIA_BASE_URL: str = "http://10.222.7.1:8001/media"
    MEDIA_STORAGE_PATH: str = "./media"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


@lru_cache
def get_settings() -> Settings:
    """
    Cached settings instance
    """
    return Settings()