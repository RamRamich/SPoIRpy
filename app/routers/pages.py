# app/routers/pages.py
# ВНИМАНИЕ: это полная замена твоего pages.py (я его не видел) — сверь маршруты.
from typing import Optional
from urllib.parse import urlparse

from fastapi import APIRouter, Cookie, Depends, Form, Request
from fastapi.responses import RedirectResponse
from sqlmodel import Session

from app import crud
from app.config import settings
from app.db import get_session
from app.i18n import SUPPORTED_LANGS, SUPPORTED_THEMES
from app.ui import get_ui_context, render

router = APIRouter(tags=["Pages"])


@router.get("/")
def index_page(request: Request, session: Session = Depends(get_session)):
    return render(request, "index.html", session)


@router.get("/projects-page")
def projects_page(request: Request, session: Session = Depends(get_session)):
    if get_ui_context(request, session)["user"] is None:
        return RedirectResponse(url="/", status_code=303)
    return render(request, "projects.html", session)


@router.get("/tasks-page")
def tasks_page(request: Request, project_id: int, session: Session = Depends(get_session)):
    if get_ui_context(request, session)["user"] is None:
        return RedirectResponse(url="/", status_code=303)
    return render(request, "tasks.html", session, project_id=project_id)


@router.post("/preferences")
def save_preferences(
    request: Request,
    theme: str = Form(...),
    language: str = Form(...),
    session: Session = Depends(get_session),
    token: Optional[str] = Cookie(default=None, alias=settings.AUTH_COOKIE_NAME),
):
    if token and theme in SUPPORTED_THEMES and language in SUPPORTED_LANGS:
        crud.update_session_prefs(session=session, token=token, theme=theme, language=language)

    # Возвращаем на ту же страницу; берём только путь и query (без внешних адресов)
    back = "/"
    referer = request.headers.get("referer")
    if referer:
        parsed = urlparse(referer)
        back = parsed.path or "/"
        if parsed.query:
            back += "?" + parsed.query
    return RedirectResponse(url=back, status_code=303)