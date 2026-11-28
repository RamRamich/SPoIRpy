# app/routers/auth.py
from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, Cookie, Depends, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session

from app import crud
from app.config import settings
from app.db import get_session
from app.i18n import DEFAULT_THEME, pick_language
from app.models import UserRegister
from app.security import new_session_token, verify_password

router = APIRouter(prefix="/auth", tags=["Auth"])

SESSION_TTL = timedelta(days=1)


# ЗАВИСИМОСТЬ ДЛЯ ЗАЩИТЫ ЭНДПОИНТОВ
def get_current_user(
    session: Session = Depends(get_session),
    token: Optional[str] = Cookie(default=None, alias=settings.AUTH_COOKIE_NAME),
) -> int:
    if not token:
        raise HTTPException(status_code=401, detail="Не авторизован")
    db_session = crud.get_session_by_id(session=session, token=token)
    if not db_session:
        raise HTTPException(status_code=401, detail="Не авторизован")
    if db_session.expires_at < datetime.utcnow():
        crud.delete_session(session=session, token=token)
        raise HTTPException(status_code=401, detail="Сессия истекла")
    return db_session.user_id


# РЕГИСТРАЦИЯ
@router.post("/register")
def register(
    username: str = Form(...),
    email: str = Form(...),
    full_name: str = Form(...),
    password: str = Form(...),
    session: Session = Depends(get_session),
):
    user_data = UserRegister(username=username, email=email, full_name=full_name, password=password)
    try:
        crud.create_user_with_password(session=session, user_data=user_data)
    except IntegrityError:  # дубликат логина или email (UNIQUE в БД)
        session.rollback()
        return HTMLResponse(
            "<h3>Пользователь с таким логином или email уже существует. <a href='/'>Назад</a></h3>",
            status_code=400,
        )
    return RedirectResponse(url="/", status_code=303)


# ВХОД
@router.post("/login")
def login(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    session: Session = Depends(get_session),
):
    db_user = crud.get_user_by_username(session, username=username)
    if not db_user or not verify_password(password, db_user.password_hash):
        return HTMLResponse("<h3>Неверный логин или пароль. <a href='/'>Назад</a></h3>", status_code=401)

    # Идентификатор сессии — случайная строка; все данные сессии лежат в БД
    token = new_session_token()
    crud.create_session(
        session=session,
        token=token,
        user_id=db_user.id,
        expires_at=datetime.utcnow() + SESSION_TTL,
        theme=DEFAULT_THEME,
        language=pick_language(request.headers.get("accept-language")),
    )

    response = RedirectResponse(url="/projects-page", status_code=303)
    response.set_cookie(
        key=settings.AUTH_COOKIE_NAME,
        value=token,
        httponly=True,
        samesite="lax",
        max_age=int(SESSION_TTL.total_seconds()),
        path="/",
    )
    return response


# TELEGRAM CALLBACK (заглушка)
@router.get("/telegram/callback")
def telegram_callback(user_id: int = 0, first_name: str = "", username: str = "") -> RedirectResponse:
    return RedirectResponse(url="/", status_code=303)


# ВЫХОД
@router.get("/logout")
def logout(
    session: Session = Depends(get_session),
    token: Optional[str] = Cookie(default=None, alias=settings.AUTH_COOKIE_NAME),
) -> RedirectResponse:
    if token:
        crud.delete_session(session=session, token=token)
    response = RedirectResponse(url="/", status_code=303)
    response.delete_cookie(key=settings.AUTH_COOKIE_NAME, path="/")
    return response