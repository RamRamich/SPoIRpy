# app/crud.py
import os
from typing import Optional, List
from datetime import datetime

from sqlmodel import Session as DBSession, select
from sqlalchemy.exc import IntegrityError

from app.models import (
    User, UserCreate, UserUpdate, UserRegister,
    Project, ProjectCreate, ProjectUpdate,
    ProjectMembers, ProjectMembersCreate,
    Task, TaskCreate, TaskUpdate,
    TaskAssigners, TaskAssignersCreate,
    TaskRoles, TaskRolesCreate,
    TaskRelations, TaskRelationsCreate,
    Files, FilesCreate,
    Session as UserSession,
)

# ПОЛЬЗОВАТЕЛИ

def create_user(session: DBSession, user_in: UserCreate) -> User:
    db_user = User.model_validate(user_in)
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return db_user


def create_user_with_password(session: DBSession, user_data: UserRegister) -> User:
    """Создает пользователя, хэшируя пароль через security.hash_password."""
    from app.security import hash_password

    db_user = User(
        username=user_data.username,
        email=user_data.email,
        full_name=user_data.full_name,
        password_hash=hash_password(user_data.password),
    )
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return db_user


def get_user(session: DBSession, user_id: int) -> Optional[User]:
    return session.get(User, user_id)


def get_user_by_username(session: DBSession, username: str) -> Optional[User]:
    return session.exec(select(User).where(User.username == username)).first()


def get_user_by_telegram_id(session: DBSession, telegram_id: int) -> Optional[User]:
    return session.exec(select(User).where(User.telegram_id == telegram_id)).first()


def get_users(session: DBSession, project_id: Optional[int] = None,
              skip: int = 0, limit: int = 100) -> List[User]:
    statement = select(User)
    if project_id is not None:
        statement = statement.join(
            ProjectMembers, User.id == ProjectMembers.user_id
        ).where(ProjectMembers.project_id == project_id)
    return session.exec(statement.offset(skip).limit(limit)).all()


def update_user(session: DBSession, user_id: int, user_in: UserUpdate) -> Optional[User]:
    db_user = session.get(User, user_id)
    if not db_user:
        return None
    for key, value in user_in.model_dump(exclude_unset=True).items():
        setattr(db_user, key, value)
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return db_user


def delete_user(session: DBSession, user_id: int) -> bool:
    db_user = session.get(User, user_id)
    if not db_user:
        return False
    session.delete(db_user)
    session.commit()
    return True


# ПРОЕКТЫ

def create_project(session: DBSession, project_in: ProjectCreate) -> Project:
    db_project = Project.model_validate(project_in)
    session.add(db_project)
    session.commit()
    session.refresh(db_project)
    return db_project


def get_project(session: DBSession, project_id: int) -> Optional[Project]:
    return session.get(Project, project_id)


def get_projects(session: DBSession, skip: int = 0, limit: int = 100) -> List[Project]:
    return session.exec(select(Project).offset(skip).limit(limit)).all()


def get_projects_for_user(session: DBSession, user_id: int) -> List[Project]:
    """Проекты, где пользователь — участник или владелец."""
    statement = (
        select(Project)
        .outerjoin(ProjectMembers, Project.id == ProjectMembers.project_id)
        .where(
            (Project.owner_id == user_id) | (ProjectMembers.user_id == user_id)
        )
        .distinct()
    )
    return session.exec(statement).all()


def update_project(session: DBSession, project_id: int, project_in: ProjectUpdate) -> Optional[Project]:
    db_project = session.get(Project, project_id)
    if not db_project:
        return None
    for key, value in project_in.model_dump(exclude_unset=True).items():
        setattr(db_project, key, value)
    session.add(db_project)
    session.commit()
    session.refresh(db_project)
    return db_project


def delete_project(session: DBSession, project_id: int) -> bool:
    db_project = session.get(Project, project_id)
    if not db_project:
        return False
    session.delete(db_project)
    session.commit()
    return True


# УЧАСТНИКИ ПРОЕКТА

def create_project_members(session: DBSession, project_id: int, user_id: int, role: str) -> ProjectMembers:
    db_member = ProjectMembers(project_id=project_id, user_id=user_id, role=role)
    session.add(db_member)
    session.commit()
    session.refresh(db_member)
    return db_member


def get_project_members(session: DBSession, project_id: Optional[int] = None) -> List[ProjectMembers]:
    statement = select(ProjectMembers)
    if project_id is not None:
        statement = statement.where(ProjectMembers.project_id == project_id)
    return session.exec(statement).all()


def is_project_member(session: DBSession, project_id: int, user_id: int) -> bool:
    statement = select(ProjectMembers).where(
        ProjectMembers.project_id == project_id,
        ProjectMembers.user_id == user_id,
    )
    return session.exec(statement).first() is not None


def delete_project_member(session: DBSession, project_id: int, user_id: int) -> bool:
    statement = select(ProjectMembers).where(
        ProjectMembers.project_id == project_id,
        ProjectMembers.user_id == user_id,
    )
    db_member = session.exec(statement).first()
    if not db_member:
        return False
    session.delete(db_member)
    session.commit()
    return True


# ЗАДАЧИ

def create_task(session: DBSession, task_in: TaskCreate) -> Task:
    db_task = Task.model_validate(task_in)
    session.add(db_task)
    session.commit()
    session.refresh(db_task)
    return db_task


def get_task(session: DBSession, task_id: int) -> Optional[Task]:
    return session.get(Task, task_id)


def get_tasks(session: DBSession, project_id: Optional[int] = None,
              status: Optional[str] = None,
              skip: int = 0, limit: int = 100) -> List[Task]:
    statement = select(Task)
    if project_id is not None:
        statement = statement.where(Task.project_id == project_id)
    if status is not None:
        statement = statement.where(Task.status == status)
    return session.exec(statement.offset(skip).limit(limit)).all()


def update_task(session: DBSession, task_id: int, task_in: TaskUpdate) -> Optional[Task]:
    db_task = session.get(Task, task_id)
    if not db_task:
        return None
    for key, value in task_in.model_dump(exclude_unset=True).items():
        setattr(db_task, key, value)
    session.add(db_task)
    session.commit()
    session.refresh(db_task)
    return db_task


def delete_task(session: DBSession, task_id: int) -> bool:
    db_task = session.get(Task, task_id)
    if not db_task:
        return False
    session.delete(db_task)
    session.commit()
    return True


# ИСПОЛНИТЕЛИ ЗАДАЧ

def create_task_assignee(session: DBSession, task_id: int, user_id: int,
                         role_in_task: Optional[str] = None) -> TaskAssigners:
    db_row = TaskAssigners(task_id=task_id, user_id=user_id, role_in_task=role_in_task)
    session.add(db_row)
    session.commit()
    session.refresh(db_row)
    return db_row


def get_task_assignees(session: DBSession, task_id: int) -> List[TaskAssigners]:
    return session.exec(
        select(TaskAssigners).where(TaskAssigners.task_id == task_id)
    ).all()


# РОЛИ, КОТОРЫЕ ЗАТРАГИВАЕТ ЗАДАЧА

def create_task_role(session: DBSession, task_id: int, role: str) -> TaskRoles:
    db_row = TaskRoles(task_id=task_id, role=role)
    session.add(db_row)
    session.commit()
    session.refresh(db_row)
    return db_row


def get_task_roles(session: DBSession, task_id: int) -> List[TaskRoles]:
    return session.exec(
        select(TaskRoles).where(TaskRoles.task_id == task_id)
    ).all()


# СВЯЗИ МЕЖДУ ЗАДАЧАМИ

def create_task_relation(session: DBSession, task_id: int, related_task_id: int,
                         relation_type: str = "relates_to") -> TaskRelations:
    db_row = TaskRelations(
        task_id=task_id,
        related_task_id=related_task_id,
        relation_type=relation_type,
    )
    session.add(db_row)
    session.commit()
    session.refresh(db_row)
    return db_row


def get_task_relations(session: DBSession, task_id: int) -> List[TaskRelations]:
    return session.exec(
        select(TaskRelations).where(TaskRelations.task_id == task_id)
    ).all()


# ФАЙЛЫ

def create_files(session: DBSession, files_in: FilesCreate) -> Files:
    db_file = Files.model_validate(files_in)
    session.add(db_file)
    session.commit()
    session.refresh(db_file)
    return db_file


def get_file(session: DBSession, file_id: int) -> Optional[Files]:
    return session.get(Files, file_id)


def get_files(session: DBSession, skip: int = 0, limit: int = 100) -> List[Files]:
    return session.exec(select(Files).offset(skip).limit(limit)).all()


def get_task_files(session: DBSession, task_id: int) -> List[Files]:
    return session.exec(
        select(Files).where(Files.task_id == task_id)
    ).all()


def delete_files(session: DBSession, file_id: int) -> bool:
    db_file = session.get(Files, file_id)
    if not db_file:
        return False

    file_path = db_file.file_path
    session.delete(db_file)
    session.commit()

    # Удаляем физический файл, если на него больше никто не ссылается
    other = session.exec(select(Files).where(Files.file_path == file_path)).first()
    if not other and os.path.exists(file_path):
        try:
            os.remove(file_path)
        except OSError as e:
            print(f"Не удалось удалить файл {file_path}: {e}")

    return True


# СЕССИИ

def create_session(
    session: DBSession,
    token: str,
    user_id: int,
    expires_at: datetime,
    theme: str = "light",
    language: str = "ru",
) -> UserSession:
    db_session = UserSession(
        id=token,
        user_id=user_id,
        expires_at=expires_at,
        theme=theme,
        language=language,
    )
    session.add(db_session)
    session.commit()
    session.refresh(db_session)
    return db_session


def get_session_by_id(session: DBSession, token: str) -> Optional[UserSession]:
    return session.get(UserSession, token)


def update_session_prefs(session: DBSession, token: str, theme: str, language: str) -> None:
    db_session = session.get(UserSession, token)
    if not db_session:
        return
    db_session.theme = theme
    db_session.language = language
    session.add(db_session)
    session.commit()


def delete_session(session: DBSession, token: str) -> bool:
    db_session = session.get(UserSession, token)
    if not db_session:
        return False
    session.delete(db_session)
    session.commit()
    return True