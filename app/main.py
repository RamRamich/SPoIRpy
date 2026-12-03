# app/main.py
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.routers import (
    auth, pages, preferences,
    api_projects, api_tasks, api_files,
)

app = FastAPI(title="Task Manager")

# Статика
settings.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/static", StaticFiles(directory="/app/static"), name="static")

# HTML-страницы
app.include_router(pages.router)
app.include_router(preferences.router)
# Авторизация
app.include_router(auth.router)
# JSON API
app.include_router(api_projects.router)
app.include_router(api_tasks.router)
app.include_router(api_files.router)