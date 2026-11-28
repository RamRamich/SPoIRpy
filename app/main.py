# app/main.py
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.routers import (
    TaskAssigners, TaskRelations, TaskRoles,
    auth, files, pages, project_members, projects, tasks, users,
)

app = FastAPI()

app.mount("/static", StaticFiles(directory="/app/static"), name="static")

# Каждый роутер подключается один раз
for module in (
    auth, users, projects, tasks, project_members,
    TaskAssigners, TaskRelations, TaskRoles, files, pages,
):
    app.include_router(module.router)