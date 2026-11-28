# app/routers/task_assignerss.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session
from typing import List, Optional

from app.db import get_session
from app import crud
from app.models import TaskAssigners, TaskAssignersCreate

router = APIRouter(prefix="/api/task_assignerss", tags=["TaskAssignerss"])

@router.post("/", response_model=TaskAssigners, status_code=status.HTTP_201_CREATED)
def create_task_assigners(
    task_assigners_in: TaskAssignersCreate,
    session: Session = Depends(get_session)
):
    return crud.create_task_assigners(session=session, task_assigners_in=task_assigners_in)

@router.get("/", response_model=List[TaskAssigners])
def read_task_assignerss(
    user_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 100,
    session: Session = Depends(get_session)
):
    return crud.get_task_assignerss(
        session=session,
        skip=skip,
        limit=limit,
        user_id=user_id,
    )

@router.get("/{task_assigners_id}", response_model=TaskAssigners)
def get_task_assigners(
    task_assigners_id: int,
    session: Session = Depends(get_session)
):
    db_task_assigners = crud.get_task_assigners(session=session, task_assigners_id=task_assigners_id)
    if db_task_assigners is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Проект не найден"
        )
    return db_task_assigners

@router.delete("/{task_assigners_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task_assigners(
    task_assigners_id: int,
      session: Session = Depends(get_session)
      ):
    succes = crud.delete_task_assigners(session=session, task_assigners_id = task_assigners_id)
    if not succes:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Прокт не найдена"
        )
    return None    