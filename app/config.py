# app/config.py
import os
from pathlib import Path

class Settings:
    # Ключ для подписи JWT
    SECRET_KEY: str = os.getenv("SECRET_KEY", "super_secret_key_change_me_in_production")
    
    # Имя куки, где будет храниться токен
    AUTH_COOKIE_NAME: str = "session_token"
    
    # Токен твоего Telegram-бота (нужен для проверки хэша)
    # ВАЖНО: он должен быть в байтах для hmac!
    BOT_TOKEN: str = os.getenv("BOT_TOKEN", "123456789:AAAbbbCCC")
    
    @property
    def bot_token_hash_bytes(self) -> bytes:
        return self.BOT_TOKEN.encode("utf-8")

settings = Settings()