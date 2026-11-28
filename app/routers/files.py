# app/routers/filess.py
import os
import shutil
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from fastapi.responses import FileResponse
from sqlmodel import Session
from typing import List, Optional

from app.db import get_session
from app import crud
from app.models import Files, FilesCreate

router = APIRouter(prefix="/api/files", tags=["Files"])

UPLOAD_DIR = Path("/app/files")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

@router.post("/upload-file", response_model=Files, status_code=status.HTTP_201_CREATED)
def upload_file(
    task_id: int = Form(...),
    uploaded_by: int = Form(...),
    uploaded_file: UploadFile = File(...),
    session: Session = Depends(get_session)
):
    
    file_name = uploaded_file.filename
    file_path = UPLOAD_DIR / file_name
    if not crud.get_task(task_id=task_id, session=session):
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Задачи с заданным id не существует"
        )
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(uploaded_file.file, buffer)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ошибка при сохранении файла: {str(e)}"
        )
    finally:
        uploaded_file.file.close()
        
    file_size = os.path.getsize(file_path)
    
    files_in = FilesCreate(
        task_id=task_id,
        uploaded_by=uploaded_by,
        file_name=file_name,
        file_path=str(file_path), # Приводим Path к str, как в модели
        mime_type=uploaded_file.content_type,
        file_size=file_size
    )
    
    return crud.create_files(session=session, files_in=files_in)

@router.get("/", response_model=List[Files])
def get_files (session: Session = Depends(get_session), skip: int = 0, limit: int = 100):
    return crud.get_files(skip=skip,limit=limit, session=session)
    
@router.get("/task/{task_id}", response_model=List[Files])
def read_files(
    task_id: Optional[int] = None,
    session: Session = Depends(get_session)
):
    return crud.get_task_files(        
        session=session,
        task_id=task_id,
    )
       
@router.get("/download/{files_id}")
def download_file(
    files_id: int,
    session: Session = Depends(get_session) 
):
  file = crud.get_file(session=session, file_id=files_id)
  if file is None:
      raise HTTPException(status_code=404, detail="Файл не найден")
  return FileResponse(path=file.file_path, media_type=file.mime_type, filename=file.file_name)

@router.get("/{file_id}", response_model=Files)
def get_task_files(
    file_id: int,
    session: Session = Depends(get_session)
):
    db_files = crud.get_file(session=session, file_id=file_id)
    if db_files is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Файл не найден"
        )
    return db_files

@router.delete("/{files_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_files(files_id: int, session: Session=Depends(get_session)):
    succes = crud.delete_files(session=session, files_id = files_id)
    if not succes:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Прокт не найдена"
        )
    return None    

