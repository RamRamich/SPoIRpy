# app/routers/api_files.py
from fastapi import APIRouter, Depends, File, Form, UploadFile
from fastapi.responses import FileResponse
from sqlmodel import Session
from typing import List

from app import crud
from app.db import get_session
from app.deps import get_current_user
from app.models import Files
from app.services import file as file_service

router = APIRouter(prefix="/api/files", tags=["Files"])


@router.post("/upload-file", response_model=Files, status_code=201)
def upload_file(
    task_id: int = Form(...),
    uploaded_file: UploadFile = File(...),
    user_id: int = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    return file_service.save_uploaded(session, task_id, user_id, uploaded_file)


@router.get("/task/{task_id}", response_model=List[Files])
def list_task_files(
    task_id: int,
    user_id: int = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    # используем crud после проверки прав через сервис задачи
    from app.services.task import get_checked
    get_checked(session, task_id, user_id)
    return crud.get_task_files(session, task_id)


@router.get("/download/{file_id}")
def download_file(
    file_id: int,
    download: bool = False,
    user_id: int = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    file = file_service.get_checked(session, file_id, user_id)
    return FileResponse(
        path=file.file_path,
        media_type=file.mime_type,
        filename=file.file_name if download else None,
    )


@router.delete("/{file_id}", status_code=204)
def delete_file(
    file_id: int,
    user_id: int = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    file_service.delete_checked(session, file_id, user_id)