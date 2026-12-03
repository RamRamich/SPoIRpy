# app/services/file.py
import os
import shutil
from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException, UploadFile
from sqlmodel import Session

from app import crud
from app.config import settings
from app.models import Files, FilesCreate
from app.services.task import get_checked as get_task_checked

def save_uploaded(session, task_id, uploaded_by, upload):
    get_task_checked(session, task_id, uploaded_by)
    # 2. Проверка расширения и MIME
    ext = Path(upload.filename or "").suffix.lower().lstrip(".")
    if ext not in settings.ALLOWED_EXTENSIONS:
        raise HTTPException(400, f"Разрешены только: {settings.ALLOWED_EXTENSIONS}")
    if upload.content_type not in settings.ALLOWED_MIME_TYPES:
        raise HTTPException(400, f"Неверный MIME: {upload.content_type}")

    # 3. Сохраняем под уникальным именем (чтобы файлы не перезаписывали друг друга)
    settings.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    safe_name = f"{uuid4().hex}.{ext}"
    full_path = settings.UPLOAD_DIR / safe_name

    try:
        with open(full_path, "wb") as buffer:
            shutil.copyfileobj(upload.file, buffer)
    except OSError as e:
        raise HTTPException(500, f"Не удалось сохранить файл: {e}")
    finally:
        upload.file.close()

    # 4. Проверка размера — если превышен, файл удаляем и возвращаем 413
    size = os.path.getsize(full_path)
    if size > settings.MAX_FILE_SIZE:
        full_path.unlink(missing_ok=True)
        raise HTTPException(413, f"Максимальный размер: {settings.max_file_size_mb} МБ")

    # 5. Запись в БД
    return crud.create_files(
        session,
        FilesCreate(
            task_id=task_id,
            uploaded_by=uploaded_by,
            file_name=upload.filename,
            file_path=str(full_path),
            mime_type=upload.content_type,
            file_size=size,
        ),
    )


def get_checked(session, file_id, user_id):
    file = crud.get_file(session, file_id)
    if not file:
        raise HTTPException(404, "Файл не найден")
    get_task_checked(session, file.task_id, user_id)   # <-- не get_checked!
    return file



def delete_checked(session, file_id, user_id):
    file = get_checked(session, file_id, user_id)  # это уже file.get_checked — ок
    crud.delete_files(session, file.id)