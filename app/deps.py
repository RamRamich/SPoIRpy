# app/deps.py
from datetime import datetime, timezone
from typing import Optional

from fastapi import Cookie, Depends, HTTPException
from sqlmodel import Session

from app import crud
from app.config import settings
from app.db import get_session


def utcnow() -> datetime:
    """UTC без tzinfo — совместимо с DATETIME в MySQL."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


def get_current_session(
    session: Session = Depends(get_session),
    token: Optional[str] = Cookie(default=None, alias=settings.AUTH_COOKIE_NAME),
):
    if not token:
        raise HTTPException(status_code=401, detail="Not authorized")
    db_session = crud.get_session_by_id(session=session, token=token)
    if not db_session:
        raise HTTPException(status_code=401, detail="Session not found")
    if db_session.expires_at < utcnow():
        crud.delete_session(session=session, token=token)
        raise HTTPException(status_code=401, detail="Session expired")
    return db_session


def get_current_user(session_data=Depends(get_current_session)) -> int:
    return session_data.user_id