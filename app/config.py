# app/config.py
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict
from datetime import timedelta

BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="APP_", extra="ignore")

    # --- Безопасность ---
    SECRET_KEY: str = "change_me_in_production"
    BOT_TOKEN: str = "123456789:AAAbbbCCC"

    # --- Сессии и куки ---
    AUTH_COOKIE_NAME: str = "session_token"
    SESSION_TTL_DAYS: int = 1
    COOKIE_SECURE: bool = False      # True на HTTPS
    COOKIE_SAMESITE: str = "lax"

    # --- Загрузка файлов ---
    MAX_FILE_SIZE: int = 10 * 1024 * 1024   # 10 МБ
    ALLOWED_EXTENSIONS: list[str] = ["pdf"]
    ALLOWED_MIME_TYPES: list[str] = ["application/pdf"]
    UPLOAD_DIR: Path = Path("/app/files")

    # --- Регистрация и фичи ---
    ALLOW_REGISTRATION: bool = True
    ENABLE_TELEGRAM: bool = False
    DEFAULT_THEME: str = "light"

    # --- Локализация ---
    DEFAULT_LANG: str = "ru"
    SUPPORTED_LANGS: list[str] = ["ru", "en"]

    @property
    def SESSION_TTL(self) -> timedelta:
        return timedelta(days=self.SESSION_TTL_DAYS)

    @property
    def bot_token_hash_bytes(self) -> bytes:
        return self.BOT_TOKEN.encode("utf-8")

    @property
    def max_file_size_mb(self) -> int:
        return self.MAX_FILE_SIZE // (1024 * 1024)


settings = Settings()