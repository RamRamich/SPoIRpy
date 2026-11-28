# app/routers/files.py
import uuid
from pathlib import Path
from typing import List

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from sqlmodel import Session

from app import crud
from app.db import get_session
from app.models import Files, FilesCreate
from app.routers.auth import get_current_user

router = APIRouter(prefix="/api/files", tags=["Files"])

UPLOAD_DIR = Path("/app/files")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

MAX_PDF_SIZE = 10 * 1024 * 1024  # 10 МБ
CHUNK = 1024 * 1024


def _require_task_access(session: Session, task_id: int, user_id: int):
    task = crud.get_task(session, task_id)
    if task is None or not crud.user_has_project_access(session, task.project_id, user_id):
        raise HTTPException(status_code=404, detail="Задача не найдена")
    return task


def _load_accessible_file(session: Session, file_id: int, user_id: int) -> Files:
    db_file = crud.get_file(session=session, file_id=file_id)
    if db_file is None:
        raise HTTPException(status_code=404, detail="Файл не найден")
    _require_task_access(session, db_file.task_id, user_id)
    return db_file


@router.post("/upload-file", response_model=Files, status_code=status.HTTP_201_CREATED)
def upload_file(
    task_id: int = Form(...),
    uploaded_file: UploadFile = File(...),
    session: Session = Depends(get_session),
    current_user_id: int = Depends(get_current_user),
):
    _require_task_access(session, task_id, current_user_id)

    # 1. Проверка типа: расширение, Content-Type и «магические» байты %PDF-
    original_name = Path(uploaded_file.filename or "document.pdf").name
    if not original_name.lower().endswith(".pdf") or uploaded_file.content_type != "application/pdf":
        raise HTTPException(status_code=415, detail="Разрешены только PDF-файлы")
    if uploaded_file.file.read(5) != b"%PDF-":
        raise HTTPException(status_code=415, detail="Файл не является корректным PDF")
    uploaded_file.file.seek(0)

    # 2. Имя на диске генерируем сами: имя от клиента не используется как путь
    destination = UPLOAD_DIR / f"{uuid.uuid4().hex}.pdf"

    # 3. Потоковая запись с ограничением размера
    size = 0
    try:
        with open(destination, "wb") as out:
            while chunk := uploaded_file.file.read(CHUNK):
                size += len(chunk)
                if size > MAX_PDF_SIZE:
                    raise HTTPException(status_code=413, detail="Файл больше 10 МБ")
                out.write(chunk)
    except HTTPException:
        destination.unlink(missing_ok=True)
        raise
    except Exception as exc:
        destination.unlink(missing_ok=True)
        raise HTTPException(status_code=500, detail=f"Ошибка при сохранении файла: {exc}")
    finally:
        uploaded_file.file.close()

    # 4. Запись в БД; если не получилось — не оставляем «сиротский» файл
    try:
        return crud.create_files(
            session=session,
            files_in=FilesCreate(
                task_id=task_id,
                uploaded_by=current_user_id,
                file_name=original_name,
                file_path=str(destination),
                mime_type="application/pdf",
                file_size=size,
            ),
        )
    except Exception:
        session.rollback()
        destination.unlink(missing_ok=True)
        raise


@router.get("/task/{task_id}", response_model=List[Files])
def read_task_files(
    task_id: int,
    session: Session = Depends(get_session),
    current_user_id: int = Depends(get_current_user),
):
    _require_task_access(session, task_id, current_user_id)
    return crud.get_task_files(session=session, task_id=task_id)


@router.get("/download/{file_id}")
def download_file(
    file_id: int,
    download: bool = False,  # ?download=true — скачать, иначе открыть в браузере
    session: Session = Depends(get_session),
    current_user_id: int = Depends(get_current_user),
):
    db_file = _load_accessible_file(session, file_id, current_user_id)
    path = Path(db_file.file_path).resolve()
    if UPLOAD_DIR.resolve() not in path.parents or not path.is_file():
        raise HTTPException(status_code=404, detail="Файл не найден на диске")
    return FileResponse(
        path=path,
        media_type="application/pdf",
        filename=db_file.file_name,
        content_disposition_type="attachment" if download else "inline",
    )


@router.get("/{file_id}", response_model=Files)
def read_file(
    file_id: int,
    session: Session = Depends(get_session),
    current_user_id: int = Depends(get_current_user),
):
    return _load_accessible_file(session, file_id, current_user_id)


@router.delete("/{file_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_file(
    file_id: int,
    session: Session = Depends(get_session),
    current_user_id: int = Depends(get_current_user),
):
    db_file = _load_accessible_file(session, file_id, current_user_id)
    if not crud.delete_files(session=session, files_id=db_file.id):
        raise HTTPException(status_code=404, detail="Файл не найден")
    return None