# app/services/project.py
from sqlmodel import Session
from app import crud
from app.models import Project, ProjectCreate


def create_for_user(session: Session, data: ProjectCreate, user_id: int) -> Project:
    data.owner_id = user_id   # никогда не доверяем фронтенду
    project = crud.create_project(session, data)
    # Автоматически добавляем владельца как участника
    crud.create_project_members(session, project.id, user_id, "lead")
    return project


def user_can_access(session: Session, project_id: int, user_id: int) -> bool:
    members = crud.get_project_members(session, project_id=project_id)
    return any(m.user_id == user_id for m in members) or \
           any(p.id == project_id and p.owner_id == user_id
               for p in [crud.get_project(session, project_id)] if p)