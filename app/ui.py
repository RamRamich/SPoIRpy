# app/ui.py
"""Контент под конкретного пользователя: логин, тема и язык берутся из серверной сессии."""
from datetime import datetime

from fastapi import Request
from sqlmodel import Session

from app import crud
from app.config import settings
from app.i18n import DEFAULT_THEME, LANG_NAMES, STRINGS, SUPPORTED_THEMES, pick_language
from app.templating import templates


def get_ui_context(request: Request, session: Session) -> dict:
    user = None
    theme = DEFAULT_THEME
    lang = pick_language(request.headers.get("accept-language"))

    token = request.cookies.get(settings.AUTH_COOKIE_NAME)
    if token:
        db_session = crud.get_session_by_id(session=session, token=token)
        if db_session and db_session.expires_at >= datetime.utcnow():
            user = crud.get_user(session, db_session.user_id)
            theme = db_session.theme
            lang = db_session.language

    return {
        "user": user, "theme": theme, "lang": lang, "t": STRINGS[lang],
        "themes": SUPPORTED_THEMES, "lang_names": LANG_NAMES,
    }


def render(request: Request, name: str, session: Session, **extra):
    context = get_ui_context(request, session)
    context.update(extra)
    response = templates.TemplateResponse(request, name, context)
    # Ответ зависит от куки и языка браузера — кэши не должны смешивать пользователей
    response.headers["Vary"] = "Cookie, Accept-Language"
    return response