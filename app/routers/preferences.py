# app/routers/preferences.py
from typing import Optional
from urllib.parse import urlparse

from fastapi import APIRouter, Cookie, Depends, Form, Request
from fastapi.responses import RedirectResponse
from sqlmodel import Session

from app.config import settings
from app.db import get_session
from app.services import session as session_service

router = APIRouter(tags=["Preferences"])


@router.post("/preferences")
def save_preferences(
    request: Request,
    theme: str = Form(...),
    language: str = Form(...),
    session: Session = Depends(get_session),
    token: Optional[str] = Cookie(default=None, alias=settings.AUTH_COOKIE_NAME),
):
    if token:
        session_service.update_prefs(session, token, theme, language)

    back = "/"
    referer = request.headers.get("referer")
    if referer:
        parsed = urlparse(referer)
        back = parsed.path or "/"
        if parsed.query:
            back += "?" + parsed.query
    return RedirectResponse(url=back, status_code=303)