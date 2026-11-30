# app/routers/tasks.py
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel import Session

from app import crud
from app.db import get_session
from app.models import Status, Task, TaskCreate, TaskUpdate
from app.routers.auth import get_current_user

# Префикс /api/tasks — именно его использует фронтенд (tasks.js)
router = APIRouter(prefix="/api/tasks", tags=["Tasks"])


def _get_accessible_task(session: Session, task_id: int, user_id: int) -> Task:
    task = crud.get_task(session, task_id)
    if task is None or not crud.user_has_project_access(session, task.project_id, user_id):
        raise HTTPException(status_code=404, detail="Задача не найдена")
    return task


@router.post("/", response_model=Task, status_code=status.HTTP_201_CREATED)
def create_task(
    task_in: TaskCreate,
    session: Session = Depends(get_session),
    current_user_id: int = Depends(get_current_user),
):
    if not crud.user_has_project_access(session, task_in.project_id, current_user_id):
        raise HTTPException(status_code=404, detail="Проект не найден")
    task_in = task_in.model_copy(update={"creator_id": current_user_id})
    return crud.create_task(session=session, task_in=task_in)


@router.get("/", response_model=List[Task])
def read_tasks(
    project_id: int,
    task_status: Optional[Status] = Query(default=None, alias="status"),
    skip: int = 0,
    limit: int = 100,
    session: Session = Depends(get_session),
    current_user_id: int = Depends(get_current_user),
):
    if not crud.user_has_project_access(session, project_id, current_user_id):
        raise HTTPException(status_code=404, detail="Проект не найден")
    return crud.get_tasks(
        session, project_id=project_id, status=task_status, skip=skip, limit=limit
    )


@router.get("/{task_id}", response_model=Task)
def read_task(
    task_id: int,
    session: Session = Depends(get_session),
    current_user_id: int = Depends(get_current_user),
):
    return _get_accessible_task(session, task_id, current_user_id)


@router.patch("/{task_id}", response_model=Task)
def update_task(
    task_id: int,
    task_in: TaskUpdate,
    session: Session = Depends(get_session),
    current_user_id: int = Depends(get_current_user),
):
    _get_accessible_task(session, task_id, current_user_id)
    return crud.update_task(session, task_id, task_in)


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    session: Session = Depends(get_session),
    current_user_id: int = Depends(get_current_user),
):
    _get_accessible_task(session, task_id, current_user_id)
    crud.delete_task(session, task_id)
    return None