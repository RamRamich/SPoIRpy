# app/routers/projects.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session
from typing import List, Optional

from app.db import get_session
from app import crud
from app.models import Project, ProjectCreate, ProjectUpdate

router = APIRouter(prefix="/api/projects", tags=["Projects"])

@router.post("/", response_model=Project, status_code=status.HTTP_201_CREATED)
def create_project(
    project_in: ProjectCreate,
    session: Session = Depends(get_session)
):
    return crud.create_project(session=session, project_in=project_in)

@router.get("/", response_model=List[Project])
def read_projects(
    user_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 100,
    session: Session = Depends(get_session)
):
    return crud.get_projects(
        session-session,
        skip=skip,
        limit=limit,
        user_id=user_id,
    )

@router.get("/{project_id}", response_model=Project)
def get_project(
    project_id: int,
    session: Session = Depends(get_session)
):
    db_project = crud.get_project(session=session, project_id=project_id)
    if db_project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Проект не найден"
        )
    return db_project

@router.patch("/project_id", response_model=Project)
def update_project(
    project_id: int,
    project_in: ProjectUpdate,
    session: Session = Depends(get_session) 
):
    db_project = crud.update_project(session=session,project_id=project_id, project_in=project_in)
    if db_project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Проект не найдена"
        )
    return db_project

@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(
    project_id,
    session: Session =Depends(get_session)
    ):
    succes = crud.delete_project(session=session, project_id = project_id)
    if not succes:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Прокт не найдена"
        )
    return None    