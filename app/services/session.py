# app/services/session.py
from datetime import datetime
from typing import Optional
from sqlmodel import Session

from app import crud
from app.config import settings
from app.deps import utcnow
from app.models import Session as DBSession
from app.security import new_session_token


def start_session(
    session: Session, user_id: int, theme: str, language: str
) -> str:
    """Создает сессию и возвращает токен для cookie."""
    token = new_session_token()
    crud.create_session(
        session=session,
        token=token,
        user_id=user_id,
        expires_at=utcnow() + settings.SESSION_TTL,
        theme=theme,
        language=language,
    )
    return token


def end_session(session: Session, token: Optional[str]) -> None:
    if token:
        crud.delete_session(session=session, token=token)


def update_prefs(session: Session, token: str, theme: str, language: str) -> bool:
    if theme not in ("light", "dark", "colorblind"):
        return False
    if language not in settings.SUPPORTED_LANGS:
        return False
    crud.update_session_prefs(session, token, theme, language)
    return True