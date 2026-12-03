# app/routers/api_projects.py
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session
from typing import List

from app import crud
from app.db import get_session
from app.deps import get_current_user
from app.models import Project, ProjectCreate, ProjectUpdate, ProjectMembers
from app.services import project as project_service

router = APIRouter(prefix="/api/projects", tags=["Projects"])


@router.get("/", response_model=List[Project])
def list_projects(
    user_id: int = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    return crud.get_projects_for_user(session, user_id)


@router.post("/", response_model=Project, status_code=201)
def create_project(
    data: ProjectCreate,
    user_id: int = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    return project_service.create_for_user(session, data, user_id)


@router.get("/{project_id}", response_model=Project)
def get_project(
    project_id: int,
    user_id: int = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    if not project_service.user_can_access(session, project_id, user_id):
        raise HTTPException(403, "Access denied")
    project = crud.get_project(session, project_id)
    if not project:
        raise HTTPException(404, "Not found")
    return project


@router.delete("/{project_id}", status_code=204)
def delete_project(
    project_id: int,
    user_id: int = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    project = crud.get_project(session, project_id)
    if not project:
        raise HTTPException(404, "Project not found")
    if project.owner_id != user_id:
        raise HTTPException(403, "Only owner can delete")
    crud.delete_project(session, project_id)
    return None


# --- Участники ---

@router.get("/{project_id}/members", response_model=List[ProjectMembers])
def list_members(
    project_id: int,
    user_id: int = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    if not project_service.user_can_access(session, project_id, user_id):
        raise HTTPException(403, "Access denied")
    return crud.get_project_members(session, project_id)


@router.post("/{project_id}/members", response_model=ProjectMembers, status_code=201)
def add_member(
    project_id: int,
    target_user_id: int,
    role: str = "programmer",
    user_id: int = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    project = crud.get_project(session, project_id)
    if not project:
        raise HTTPException(404, "Project not found")
    if project.owner_id != user_id:
        raise HTTPException(403, "Only owner can add members")
    if crud.is_project_member(session, project_id, target_user_id):
        raise HTTPException(409, "User already a member")
    return crud.create_project_members(session, project_id, target_user_id, role)