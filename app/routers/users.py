# # app/routers/users.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session
from typing import List, Optional

from app.db import get_session
from app import crud
from app.models import User, UserCreate, UserUpdate

router = APIRouter(prefix="/api/users", tags=["Users"])

@router.post("/", response_model=User, status_code=status.HTTP_201_CREATED)
def create_user(
    user_in: UserCreate, 
    session: Session = Depends(get_session)
):
    """
    Создать нового  пользователя.
    """
    return crud.create_user(session=session, user_in=user_in)

@router.get("/", response_model=List[User])
def read_users(
    project_id: Optional[int] = None,
    status: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    session: Session = Depends(get_session)
):
    """
    Получить список пользователей.
    Можно фильтровать по `project_id` и `status`, а также использовать пагинацию (`skip`, `limit`).
    """
    return crud.get_users(
        session=session, 
        project_id=project_id, 
        skip=skip, 
        limit=limit
    )

@router.get("/{user_id}", response_model=User)
def read_user(
    user_id: int, 
    session: Session = Depends(get_session)
):
    """
    Получить пользователя по её ID.
    """
    db_user = crud.get_user(session=session, user_id=user_id)
    if db_user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Задача не найдена"
        )
    return db_user

@router.patch("/{user_id}", response_model=User)
def update_user(
    user_id: int, 
    user_in: UserUpdate, 
    session: Session = Depends(get_session)
):
    """
    Обновить пользователя (частично).
    Используем PATCH, так как клиент может прислать только измененные поля (например, только статус).
    """
    db_user = crud.update_user(session=session, user_id=user_id, user_in=user_in)
    if db_user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Задача не найдена"
        )
    return db_user

@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
    user_id: int, 
    session: Session = Depends(get_session)
):
    """
    Удалить пользователя по ID.
    """
    success = crud.delete_user(session=session, user_id=user_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Задача не найдена"
        )
    return None