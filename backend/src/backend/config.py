from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

DEFAULT_SECRET_KEY = "change-me-in-production"
DEFAULT_ADMIN_PASSWORD = "admin123"


class Settings(BaseSettings):
    app_name: str = "Sethu's Studio"
    environment: str = "development"
    database_url: str = Field(default="sqlite:///./sethu_business_platform.db")
    secret_key: str = Field(default=DEFAULT_SECRET_KEY)
    algorithm: str = Field(default="HS256")
    access_token_expire_minutes: int = Field(default=60)
    admin_password: str = Field(default=DEFAULT_ADMIN_PASSWORD)
    # Comma-separated browser origins allowed to call the API, e.g. https://<site>.netlify.app
    cors_origins: str = Field(
        default="http://localhost:5173,http://127.0.0.1:5173,http://localhost:5175,http://127.0.0.1:5175"
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    def uses_default_credentials(self) -> bool:
        return self.secret_key == DEFAULT_SECRET_KEY or self.admin_password == DEFAULT_ADMIN_PASSWORD

    @property
    def is_production(self) -> bool:
        return self.environment != "development"

    @property
    def cors_origin_list(self) -> list[str]:
        # Browsers send origins without a trailing slash, so strip one if it was pasted in.
        return [origin.strip().rstrip("/") for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
