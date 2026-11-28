# app/api/project_memberss.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session
from typing import List, Optional

from app.db import get_session
from app import crud
from app.models import ProjectMembers, ProjectMembersCreate

router = APIRouter(prefix="/project_memberss", tags=["ProjectMemberss"])

@router.post("/", response_model=ProjectMembers, status_code=status.HTTP_201_CREATED)
def create_project_members(
    project_members_in: ProjectMembersCreate, 
    session: Session = Depends(get_session)
):
    """
    Создать новую задачу.
    """
    return crud.create_project_members(session=session, project_members_in=project_members_in)

@router.get("/", response_model=List[ProjectMembers])
def read_project_memberss(
    project_id: Optional[int] = None,
    status: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    session: Session = Depends(get_session)
):
    """
    Получить список задач.
    Можно фильтровать по `project_id` и `status`, а также использовать пагинацию (`skip`, `limit`).
    """
    return crud.get_project_memberss(
        session=session, 
        project_id=project_id, 
        status=status, 
        skip=skip, 
        limit=limit
    )

@router.get("/{project_members_id}", response_model=ProjectMembers)
def read_project_members(
    project_members_id: int, 
    session: Session = Depends(get_session)
):
    """
    Получить задачу по её ID.
    """
    db_project_members = crud.get_project_members(session=session, project_members_id=project_members_id)
    if db_project_members is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Задача не найдена"
        )
    return db_project_members

@router.delete("/{project_members_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project_members(
    project_members_id: int, 
    session: Session = Depends(get_session)
):
    """
    Удалить задачу по ID.
    """
    success = crud.delete_project_members(session=session, project_members_id=project_members_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Задача не найдена"
        )
    return None