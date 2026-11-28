# app/crud.py
from app.security import hash_password  
import os
from typing import Optional, List
from sqlmodel import Session, select
from app.models import (
    User, UserCreate, UserRegister, UserUpdate,
    Task, TaskCreate, TaskUpdate,
    Project, ProjectCreate, ProjectUpdate,
    ProjectMembers, ProjectMembersCreate,
    TaskAssigners, TaskAssignersCreate,
    TaskRoles, TaskRolesCreate,
    TaskRelations, TaskRelationsCreate,
    Files, FilesCreate, Session as DBSession
)
from datetime import datetime, timezone

# ПОЛЬЗОВАТЕЛИ

def create_user(session: Session, user_in: UserCreate) -> User:
    db_user = User.model_validate(user_in)
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return db_user

def create_user_from_telegram(session: Session, telegram_id: int, first_name: str, username: Optional[str] = None) -> User:
    user_in = UserCreate(
        username=username or f"tg_{telegram_id}",
        email=f"tg_{telegram_id}@telegram.local",
        password_hash="telegram_auth",
        full_name=first_name,
        telegram_id=telegram_id
    )
    return create_user(session=session, user_in=user_in)

def create_user_with_password(session: Session, user_data: UserRegister) -> User:
    """Создает пользователя, хэшируя пароль"""
    password_hash = hash_password(user_data.password)
    db_user = User(
        username=user_data.username,
        email=user_data.email,
        full_name=user_data.full_name,
        password_hash=password_hash
    )
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return db_user

def get_user(session: Session, user_id: int) -> Optional[User]:
    return session.get(User, user_id)

def get_user_by_username(session: Session, username: str) -> Optional[User]:
    return session.exec(select(User).where(User.username == username)).first()

def get_user_by_telegram_id(session: Session, telegram_id: int) -> Optional[User]:
    return session.exec(select(User).where(User.telegram_id == telegram_id)).first()

def get_users(session: Session, project_id: Optional[int] = None, skip: int = 0, limit: int = 100) -> List[User]:
    statement = select(User)
    if project_id is not None:
        statement = statement.join(ProjectMembers, User.id == ProjectMembers.user_id).where(ProjectMembers.project_id == project_id)
    
    statement = statement.offset(skip).limit(limit)
    return session.exec(statement).all()

def update_user(session: Session, user_id: int, user_in: UserUpdate) -> Optional[User]:
    db_user = session.get(User, user_id)
    if not db_user:
        return None
    update_data = user_in.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_user, key, value)
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return db_user

def delete_user(session: Session, user_id: int) -> bool:
    db_user = session.get(User, user_id)
    if not db_user:
        return False
    session.delete(db_user)
    session.commit()
    return True

# ЗАДАЧИ

def create_task(session: Session, task_in: TaskCreate) -> Task:
    db_task = Task.model_validate(task_in)
    session.add(db_task)
    session.commit()
    session.refresh(db_task)
    return db_task

def get_task(session: Session, task_id: int) -> Optional[Task]:
    return session.get(Task, task_id)

def get_tasks(session: Session, project_id: Optional[int] = None, status: Optional[str] = None, skip: int = 0, limit: int = 100) -> List[Task]:
    statement = select(Task)
    if project_id is not None:
        statement = statement.where(Task.project_id == project_id)
    if status is not None:
        statement = statement.where(Task.status == status)
    
    statement = statement.offset(skip).limit(limit)
    return session.exec(statement).all()

def update_task(session: Session, task_id: int, task_in: TaskUpdate) -> Optional[Task]:
    db_task = session.get(Task, task_id)
    if not db_task:
        return None
    update_data = task_in.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_task, key, value)
    session.add(db_task)
    session.commit()
    session.refresh(db_task)
    return db_task

def delete_task(session: Session, task_id: int) -> bool:
    db_task = session.get(Task, task_id)
    if not db_task:
        return False
    session.delete(db_task)
    session.commit()
    return True

# ПРОЕКТЫ

def create_project(session: Session, project_in: ProjectCreate) -> Project:
    db_project = Project.model_validate(project_in)
    session.add(db_project)
    session.commit()
    session.refresh(db_project)
    return db_project

def get_project(session: Session, project_id: int) -> Optional[Project]:
    return session.get(Project, project_id)

def get_projects(session: Session, skip: int = 0, limit: int = 100, user_id: int = 0) -> List[Project]:
    if user_id:
        statement = select(Project).join(ProjectMembers, Project.id == ProjectMembers.project_id).where(ProjectMembers.user_id == user_id)
        return session.exec(statement).all()
    statement = select(Project).offset(skip).limit(limit)
    return session.exec(statement).all()

def update_project(session: Session, project_id: int, project_in: ProjectUpdate) -> Optional[Project]:
    db_project = session.get(Project, project_id)
    if not db_project:
        return None
    update_data = project_in.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_project, key, value)
    session.add(db_project)
    session.commit()
    session.refresh(db_project)
    return db_project

def delete_project(session: Session, project_id: int) -> bool:
    db_project = session.get(Project, project_id)
    if not db_project:
        return False
    session.delete(db_project)
    session.commit()
    return True

# УЧАСТНИКИ ПРОЕКТА

def create_project_members(session: Session, project_members_in: ProjectMembersCreate) -> ProjectMembers:
    db_ProjectMembers = ProjectMembers.model_validate(project_members_in)
    session.add(db_ProjectMembers)
    session.commit()
    session.refresh(db_ProjectMembers)
    return db_ProjectMembers

def get_project_members(session: Session, project_id: Optional[int] = None) -> List[ProjectMembers]:
    statement = select(ProjectMembers)
    if project_id is not None:
        statement = statement.where(ProjectMembers.project_id == project_id)
    return session.exec(statement).all()

# ИСПОЛНИТЕЛИ ЗАДАЧ

def create_task_assignes(session: Session, task_assignes_in: TaskAssignersCreate) -> TaskAssigners:
    db_TaskAssigners = TaskAssigners.model_validate(task_assignes_in)
    session.add(db_TaskAssigners)
    session.commit()
    session.refresh(db_TaskAssigners)
    return db_TaskAssigners

def get_task_assignes(session: Session, task_id: Optional[int] = None) -> List[TaskAssigners]:
    statement = select(TaskAssigners)
    if task_id is not None:
        statement = statement.where(TaskAssigners.task_id == task_id)
    return session.exec(statement).all()

# РОЛИ, КОТОРЫЕ ЗАТРАГИВАЕТ ЗАДАЧА

def create_task_roles(session: Session, task_role_in: TaskRolesCreate) -> TaskRoles:
    db_TaskRoles = TaskRoles.model_validate(task_role_in)
    session.add(db_TaskRoles)
    session.commit()
    session.refresh(db_TaskRoles)
    return db_TaskRoles

def get_task_roles(session: Session, task_id: Optional[int] = None) -> List[TaskRoles]:
    statement = select(TaskRoles)
    if task_id is not None:
        # ИСПРАВЛЕНО: TaskRoles.task_id, а не TaskRoles.task
        statement = statement.where(TaskRoles.task_id == task_id)
    return session.exec(statement).all()

# СВЯЗИ МЕЖДУ ЗАДАЧАМИ

def create_task_relations(session: Session, task_relations_in: TaskRelationsCreate) -> TaskRelations:
    db_TaskRelations = TaskRelations.model_validate(task_relations_in)
    session.add(db_TaskRelations)
    session.commit()
    session.refresh(db_TaskRelations)
    return db_TaskRelations

def get_task_relations(session: Session, task_id: Optional[int] = None) -> List[TaskRelations]:
    statement = select(TaskRelations)
    if task_id is not None:
        statement = statement.where(TaskRelations.task_id == task_id)
    return session.exec(statement).all()

# ФАЙЛЫ

def create_files(session: Session, files_in: FilesCreate) -> Files:
    db_Files = Files.model_validate(files_in)
    session.add(db_Files)
    session.commit()
    session.refresh(db_Files)
    return db_Files

def get_task_files(session: Session, task_id: Optional[int] = None) -> List[Files]:
    statement = select(Files)
    if task_id is not None:
        statement = statement.where(Files.task_id == task_id)
    return session.exec(statement).all()

def get_file(session: Session, file_id: Optional[int]) -> Files:
    statement = select(Files).where(Files.id==file_id)
    return session.exec(statement).first()

def get_files(session: Session, skip: int = 0, limit: int = 100) -> List[Files]:
    statement = select(Files).where().offset(skip).limit(limit)
    return session.exec(statement).all()

def delete_files(session: Session, files_id: int) -> bool:
    db_file = session.get(Files, files_id)
    if not db_file:
        return False
    
    file_path = db_file.file_path
    
    session.delete(db_file)
    session.commit()
    
    statement = select(Files).where(Files.file_path == file_path)
    other_files = session.exec(statement).all()
    
    if not other_files:
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
        except Exception as e:
            print(f"Ошибка при удалении файла {file_path}: {e}")
            
    return True

# Сессии

def create_session(
    session: Session, token: str, user_id: int, expires_at: datetime,
    theme: str = "light", language: str = "ru",
) -> DBSession:
    db_session = DBSession(
        id=token, user_id=user_id, expires_at=expires_at, theme=theme, language=language
    )
    session.add(db_session)
    session.commit()
    session.refresh(db_session)
    return db_session


def get_session_by_id(session: Session, token: str) -> Optional[DBSession]:
    return session.get(DBSession, token)


def delete_session(session: Session, token: str) -> bool:
    db_session = session.get(DBSession, token)
    if not db_session:
        return False
    session.delete(db_session)
    session.commit()
    return True


def update_session_prefs(session: Session, token: str, theme: str, language: str) -> Optional[DBSession]:
    db_session = session.get(DBSession, token)
    if not db_session:
        return None
    db_session.theme = theme
    db_session.language = language
    session.add(db_session)
    session.commit()
    session.refresh(db_session)
    return db_session


def delete_expired_sessions(session: Session) -> int:
    expired = session.exec(select(DBSession).where(DBSession.expires_at < datetime.utcnow())).all()
    for item in expired:
        session.delete(item)
    session.commit()
    return len(expired)


def user_has_project_access(session: Session, project_id: int, user_id: int) -> bool:
    """Владелец проекта или его участник."""
    project = session.get(Project, project_id)
    if not project:
        return False
    if project.owner_id == user_id:
        return True
    member = session.exec(
        select(ProjectMembers).where(
            ProjectMembers.project_id == project_id, ProjectMembers.user_id == user_id
        )
    ).first()
    return member is not None