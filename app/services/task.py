# app/services/task.py
from sqlmodel import Session
from fastapi import HTTPException

from app import crud
from app.models import Task, TaskCreate, TaskUpdate
from app.services.project import user_can_access


def create_in_project(
    session: Session, data: TaskCreate, user_id: int, project_id: int
) -> Task:
    """Создает задачу только если пользователь — участник проекта."""
    if not user_can_access(session, project_id, user_id):
        raise HTTPException(403, "Вы не участник этого проекта")

    data.project_id = project_id
    data.creator_id = user_id
    return crud.create_task(session, data)


def list_for_project(
    session: Session, project_id: int, user_id: int, status: str | None = None
) -> list[Task]:
    if not user_can_access(session, project_id, user_id):
        raise HTTPException(403, "Вы не участник этого проекта")
    return crud.get_tasks(session, project_id=project_id, status=status)


def get_checked(session: Session, task_id: int, user_id: int) -> Task:
    task = crud.get_task(session, task_id)
    if not task:
        raise HTTPException(404, "Задача не найдена")
    if not user_can_access(session, task.project_id, user_id):
        raise HTTPException(403, "Нет доступа к задаче")
    return task


def update_checked(
    session: Session, task_id: int, data: TaskUpdate, user_id: int
) -> Task:
    task = get_checked(session, task_id, user_id)
    return crud.update_task(session, task.id, data)


def delete_checked(session: Session, task_id: int, user_id: int) -> None:
    task = get_checked(session, task_id, user_id)
    crud.delete_task(session, task.id)