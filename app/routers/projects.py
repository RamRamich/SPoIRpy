# app/routers/projects.py
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session

from app import crud
from app.db import get_session
from app.models import Project, ProjectCreate, ProjectMembersCreate, ProjectUpdate
from app.routers.auth import get_current_user

router = APIRouter(prefix="/api/projects", tags=["Projects"])


def _get_accessible_project(session: Session, project_id: int, user_id: int) -> Project:
    project = crud.get_project(session, project_id)
    if project is None or not crud.user_has_project_access(session, project_id, user_id):
        raise HTTPException(status_code=404, detail="Проект не найден")
    return project


def _require_owner(project: Project, user_id: int) -> None:
    if project.owner_id != user_id:
        raise HTTPException(status_code=403, detail="Только владелец проекта может это делать")


@router.post("/", response_model=Project, status_code=status.HTTP_201_CREATED)
def create_project(
    project_in: ProjectCreate,
    session: Session = Depends(get_session),
    current_user_id: int = Depends(get_current_user),
):
    # owner_id из запроса игнорируем: владелец — тот, кто вошёл
    project_in = project_in.model_copy(update={"owner_id": current_user_id})
    project = crud.create_project(session=session, project_in=project_in)
    # владелец сразу становится участником (список проектов строится по project_members)
    crud.create_project_members(
        session=session,
        project_members_in=ProjectMembersCreate(
            project_id=project.id, user_id=current_user_id, role="lead"
        ),
    )
    return project


@router.get("/", response_model=List[Project])
def read_projects(
    skip: int = 0,
    limit: int = 100,
    session: Session = Depends(get_session),
    current_user_id: int = Depends(get_current_user),
):
    return crud.get_projects(session=session, skip=skip, limit=limit, user_id=current_user_id)


@router.get("/{project_id}", response_model=Project)
def read_project(
    project_id: int,
    session: Session = Depends(get_session),
    current_user_id: int = Depends(get_current_user),
):
    return _get_accessible_project(session, project_id, current_user_id)


@router.patch("/{project_id}", response_model=Project)
def update_project(
    project_id: int,
    project_in: ProjectUpdate,
    session: Session = Depends(get_session),
    current_user_id: int = Depends(get_current_user),
):
    project = _get_accessible_project(session, project_id, current_user_id)
    _require_owner(project, current_user_id)
    if "owner_id" in project_in.model_fields_set:
        raise HTTPException(status_code=400, detail="Смена владельца не поддерживается")
    return crud.update_project(session=session, project_id=project_id, project_in=project_in)


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(
    project_id: int,
    session: Session = Depends(get_session),
    current_user_id: int = Depends(get_current_user),
):
    project = _get_accessible_project(session, project_id, current_user_id)
    _require_owner(project, current_user_id)
    crud.delete_project(session=session, project_id=project_id)
    return None