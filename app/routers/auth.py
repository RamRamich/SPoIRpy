# app/routers/auth.py
from fastapi import APIRouter, Cookie, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session

from app import crud, services
from app.config import settings
from app.db import get_session
from app.i18n import pick_language
from app.models import UserRegister
from app.security import verify_password
from app.services import session as session_service

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register")
def register(
    username: str = Form(...),
    email: str = Form(...),
    full_name: str = Form(...),
    password: str = Form(...),
    session: Session = Depends(get_session),
):
    if not settings.ALLOW_REGISTRATION:
        return HTMLResponse("<h3>Регистрация отключена.</h3>", status_code=403)

    user_data = UserRegister(
        username=username,
        email=email,
        full_name=full_name,
        password=password,
    )

    try:
        crud.create_user_with_password(session=session, user_data=user_data)
    except IntegrityError:
        session.rollback()
        return HTMLResponse(
            "<h3>Пользователь с таким логином или email уже существует. "
            "<a href='/'>Назад</a></h3>",
            status_code=400,
        )

    return RedirectResponse(url="/", status_code=303)


@router.post("/login")
def login(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    session: Session = Depends(get_session),
):
    user = crud.get_user_by_username(session, username)
    if not user or not verify_password(password, user.password_hash):
        return HTMLResponse(
            "<h3>Неверный логин или пароль. <a href='/'>Назад</a></h3>", status_code=401
        )

    token = session_service.start_session(
        session,
        user_id=user.id,
        theme=settings.DEFAULT_THEME,
        language=pick_language(request.headers.get("accept-language")),
    )

    response = RedirectResponse(url="/projects-page", status_code=303)
    response.set_cookie(
        key=settings.AUTH_COOKIE_NAME,
        value=token,
        httponly=True,
        samesite=settings.COOKIE_SAMESITE,
        secure=settings.COOKIE_SECURE,
        max_age=int(settings.SESSION_TTL.total_seconds()),
        path="/",
    )
    return response


@router.get("/logout")
def logout(
    session: Session = Depends(get_session),
    token: str | None = Cookie(default=None, alias=settings.AUTH_COOKIE_NAME),
):
    session_service.end_session(session, token)
    response = RedirectResponse(url="/", status_code=303)
    response.delete_cookie(settings.AUTH_COOKIE_NAME, path="/")
    return response