# app/routers/api_tasks.py
from fastapi import APIRouter, Depends, Query
from sqlmodel import Session
from typing import List, Optional

from app.db import get_session
from app.deps import get_current_user
from app.models import Task, TaskCreate, TaskUpdate
from app.services import task as task_service

router = APIRouter(prefix="/api/tasks", tags=["Tasks"])


@router.get("/", response_model=List[Task])
def list_tasks(
    project_id: int = Query(...),
    status: Optional[str] = None,
    user_id: int = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    return task_service.list_for_project(session, project_id, user_id, status)


@router.post("/", response_model=Task, status_code=201)
def create_task(
    data: TaskCreate,
    user_id: int = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    # project_id уже приходит в JSON-теле (TaskCreate.project_id)
    return task_service.create_in_project(session, data, user_id, data.project_id)