# app/routers/api_users.py
from fastapi import APIRouter, Depends
from sqlmodel import Session
from typing import List

from app import crud
from app.db import get_session
from app.deps import get_current_user
from app.models import User

router = APIRouter(prefix="/api/users", tags=["Users"])


@router.get("/", response_model=List[User])
def list_users(
    _user_id: int = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    return crud.get_users(session)