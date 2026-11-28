# app/config.py
import os

class Settings:
    SECRET_KEY: str = os.getenv("SECRET_KEY", "super_secret_key_change_me_in_production")
    AUTH_COOKIE_NAME: str = "session_token"
    
    BOT_TOKEN: str = os.getenv("BOT_TOKEN", "123456789:AAAbbbCCC")
    
    @property
    def bot_token_hash_bytes(self) -> bytes:
        return self.BOT_TOKEN.encode("utf-8")

settings = Settings()