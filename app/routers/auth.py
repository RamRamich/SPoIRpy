import hmac
import jwt
from datetime import datetime, timezone, timedelta
from typing import Optional

from fastapi import APIRouter, HTTPException, Query, Depends, Cookie, Request, Response
from fastapi.responses import RedirectResponse
from sqlmodel import Session

from app import crud
from app.db import get_session
from app.config import settings
from app.models import Session as DBSession, User

router = APIRouter(tags=["auth"])

# 1. ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ И ЗАВИСИМОСТИ

def has_correct_hash(request: Request) -> bool:
    """Проверяет подпись Telegram (защита от подделки данных)"""
    params = request.query_params._dict
    expected_hash = params.pop("hash", None)
    if not expected_hash:
        return False
        
    sorted_params = sorted(f"{x}={y}" for x, y in params.items())
    data_check_bytes = "\n".join(sorted_params).encode()
    
    # settings.bot_token_hash_bytes должен возвращать bytes
    computed_hash = hmac.new(settings.bot_token_hash_bytes, data_check_bytes, "sha256")
    return hmac.compare_digest(computed_hash.hexdigest(), expected_hash)


def get_current_user(
    session: Session = Depends(get_session),
    session_id: Optional[str] = Cookie(default=None, alias="session_token") 
) -> int:
    """
    Зависимость для защиты роутеров. 
    Читает токен из cookie, проверяет его в БД и возвращает ID пользователя.
    """
    if not session_id:
        raise HTTPException(status_code=401, detail="Не авторизован (кука отсутствует)")
    
    db_session = crud.get_session_by_id(session=session, token=session_id)
    
    if not db_session:
        raise HTTPException(status_code=401, detail="Сессия не найдена или истекла")
        
    # Сравниваем с datetime.utcnow(), так как в БД лежит naive datetime
    if db_session.expires_at < datetime.utcnow():
        crud.delete_session(session=session, token=session_id)
        raise HTTPException(status_code=401, detail="Сессия истекла")
        
    return db_session.user_id


# 2. ЭНДПОИНТЫ АВТОРИЗАЦИИ

@router.get("/telegram/callback")
def telegram_callback(
    session: Session = Depends(get_session),
    request: Request = None,
    user_id: int = Query(alias="id"),
    first_name: str = Query(),
    username: Optional[str] = Query(default=None),
    photo_url: Optional[str] = Query(default=None),
    auth_date: int = Query()
) -> RedirectResponse:
    """
    Callback, куда Telegram перенаправляет пользователя после нажатия кнопки "Войти".
    """
    # 1. Проверяем, что данные не подделаны
    if not has_correct_hash(request):
        raise HTTPException(401, detail="Authentication failed (Invalid hash)")

    # 2. Ищем пользователя в БД по Telegram ID. Если нет — создаем.
    db_user = crud.get_user_by_telegram_id(session, telegram_id=user_id)
    if not db_user:
        db_user = crud.create_user_from_telegram(
            session, 
            telegram_id=user_id, 
            first_name=first_name, 
            username=username, 
            photo_url=photo_url
        )

    # 3. Генерируем JWT-токен
    token = jwt.encode({"user_id": db_user.id}, settings.SECRET_KEY, algorithm="HS256")
    
    # 4. Сохраняем сессию в БД (на 7 дней)
    expires_at = datetime.utcnow() + timedelta(days=7)
    crud.create_session(session=session, token=token, user_id=db_user.id, expires_at=expires_at)

    # 5. Создаем ответ и ставим куку
    response = RedirectResponse(url="/", status_code=303)
    response.set_cookie(
        key="session_token", # Должно совпадать с alias в get_current_user
        value=token, 
        httponly=True,       # Защита от XSS
        max_age=7 * 24 * 60 * 60, # 7 дней в секундах
        path="/"
    )
    return response


@router.get("/logout")
def logout(
    session: Session = Depends(get_session), 
    session_id: Optional[str] = Cookie(default=None, alias="session_token") 
) -> RedirectResponse:
    """
    Выход из системы. Удаляет сессию из БД и стирает куку.
    """
    # 1. Удаляем сессию из БД, если токен передан
    if session_id:
        crud.delete_session(session=session, token=session_id)
    
    # 2. Создаем ответ и удаляем куку
    response = RedirectResponse(url="/", status_code=303)
    response.delete_cookie(
        key="session_token", 
        path="/", 
        httponly=True
    )
    return response