# app/routers/task_relationss.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session
from typing import List, Optional

from app.db import get_session
from app import crud
from app.models import TaskRelations, TaskRelationsCreate

router = APIRouter(prefix="/api/task_relationss", tags=["TaskRelationss"])

@router.post("/", response_model=TaskRelations, status_code=status.HTTP_201_CREATED)
def create_task_relations(
    task_relations_in: TaskRelationsCreate,
    session: Session = Depends(get_session)
):
    return crud.create_task_relations(session=session, task_relations_in=task_relations_in)

@router.get("/", response_model=List[TaskRelations])
def read_task_relationss(
    user_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 100,
    session: Session = Depends(get_session)
):
    return crud.get_task_relationss(
        session-session,
        skip=skip,
        limit=limit,
        user_id=user_id,
    )

@router.get("/{task_relations_id}", response_model=TaskRelations)
def get_task_relations(
    task_relations_id: int,
    session: Session = Depends(get_session)
):
    db_task_relations = crud.get_task_relations(session=session, task_relations_id=task_relations_id)
    if db_task_relations is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Проект не найден"
        )
    return db_task_relations

@router.delete("/{task_relations_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task_relations(
    task_relations_id,
    session: Session = Depends(get_session)
      ):
    succes = crud.delete_task_relations(session=session, task_relations_id = task_relations_id)
    if not succes:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Прокт не найдена"
        )
    return None    