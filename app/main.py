from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from app.index import index
from app.routers import users
from app.routers import tasks
from app.routers import projects
from app.routers import files
from app.routers import project_members
from app.routers import TaskAssigners
from app.routers import TaskRelations
from app.routers import TaskRoles
from app.routers import auth


app = FastAPI()

app.include_router(users.router)
app.include_router(tasks.router)
app.include_router(projects.router)
app.include_router(files.router)
app.include_router(project_members.router)
app.include_router(TaskAssigners.router)
app.include_router(TaskRelations.router)
app.include_router(TaskRoles.router)
app.include_router(auth.router)



app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


@app.get("/")
async def index_route(request: Request):
    return index(request, templates)





