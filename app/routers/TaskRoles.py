# app/routers/task_roless.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session
from typing import List, Optional

from app.db import get_session
from app import crud
from app.models import TaskRoles, TaskRolesCreate

router = APIRouter(prefix="/api/task_roless", tags=["TaskRoless"])

@router.post("/", response_model=TaskRoles, status_code=status.HTTP_201_CREATED)
def create_task_roles(
    task_roles_in: TaskRolesCreate,
    session: Session = Depends(get_session)
):
    return crud.create_task_roles(session=session, task_roles_in=task_roles_in)

@router.get("/", response_model=List[TaskRoles])
def read_task_roless(
    user_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 100,
    session: Session = Depends(get_session)
):
    return crud.get_task_roless(
        session-session,
        skip=skip,
        limit=limit,
        user_id=user_id,
    )

@router.get("/{task_roles_id}", response_model=TaskRoles)
def get_task_roles(
    task_roles_id: int,
    session: Session = Depends(get_session)
):
    db_task_roles = crud.get_task_roles(session=session, task_roles_id=task_roles_id)
    if db_task_roles is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Проект не найден"
        )
    return db_task_roles

@router.delete("/{task_roles_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task_roles(
    task_roles_id,
    session: Session = Depends(get_session)
    ):
    succes = crud.delete_task_roles(session=session, task_roles_id = task_roles_id)
    if not succes:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Прокт не найдена"
        )
    return None    