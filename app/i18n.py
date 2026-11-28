# app/i18n.py
from typing import Optional

SUPPORTED_LANGS = ("ru", "en")
DEFAULT_LANG = "ru"
SUPPORTED_THEMES = ("light", "dark", "colorblind")
DEFAULT_THEME = "light"
LANG_NAMES = {"ru": "Русский", "en": "English"}

STRINGS = {
    "ru": {
        "app_title": "Менеджер задач",
        "nav_home": "Главная", "nav_projects": "Проекты", "nav_logout": "Выйти",
        "hello": "Привет", "theme": "Тема", "language": "Язык", "apply": "Применить",
        "theme_light": "Светлая", "theme_dark": "Тёмная", "theme_colorblind": "Для дальтоников",
        "login_title": "Вход в систему", "login": "Вход", "register": "Регистрация",
        "username": "Логин", "password": "Пароль", "email": "Email", "full_name": "Имя и фамилия",
        "sign_in": "Войти", "sign_up": "Зарегистрироваться",
        "already_in": "Вы вошли как", "go_projects": "Перейти к проектам",
        "projects_title": "Мои проекты", "loading": "Загрузка…",
        "new_project": "Создать проект", "project_name": "Название проекта",
        "description": "Описание", "create": "Создать", "no_description": "Без описания",
        "no_projects": "Проектов пока нет. Создайте первый ниже.",
        "open_tasks": "Открыть задачи", "not_authorized": "Войдите, чтобы продолжить.",
        "load_error": "Не удалось загрузить данные.", "create_error": "Не удалось создать.",
        "tasks_title": "Задачи проекта", "new_task": "Новая задача",
        "task_title": "Название задачи", "add_task": "Добавить задачу",
        "task_list": "Список задач", "no_tasks": "В проекте пока нет задач.",
        "status": "Статус", "upload_title": "Загрузить PDF к задаче",
        "choose_task": "Выберите задачу…", "drop_hint": "Перетащите PDF сюда или нажмите для выбора",
        "pick_task_first": "Сначала выберите задачу.", "pdf_only": "Можно загружать только PDF.",
        "uploading": "Загрузка", "uploaded": "Файл загружен.", "upload_error": "Не удалось загрузить файл.",
        "open": "Открыть", "download": "Скачать", "files": "Файлы",
    },
    "en": {
        "app_title": "Task Manager",
        "nav_home": "Home", "nav_projects": "Projects", "nav_logout": "Log out",
        "hello": "Hello", "theme": "Theme", "language": "Language", "apply": "Apply",
        "theme_light": "Light", "theme_dark": "Dark", "theme_colorblind": "Colour-blind safe",
        "login_title": "Sign in", "login": "Log in", "register": "Sign up",
        "username": "Username", "password": "Password", "email": "Email", "full_name": "Full name",
        "sign_in": "Log in", "sign_up": "Create account",
        "already_in": "Signed in as", "go_projects": "Go to projects",
        "projects_title": "My projects", "loading": "Loading…",
        "new_project": "Create project", "project_name": "Project name",
        "description": "Description", "create": "Create", "no_description": "No description",
        "no_projects": "No projects yet. Create the first one below.",
        "open_tasks": "Open tasks", "not_authorized": "Log in to continue.",
        "load_error": "Could not load data.", "create_error": "Could not create.",
        "tasks_title": "Project tasks", "new_task": "New task",
        "task_title": "Task title", "add_task": "Add task",
        "task_list": "Task list", "no_tasks": "This project has no tasks yet.",
        "status": "Status", "upload_title": "Attach a PDF to a task",
        "choose_task": "Choose a task…", "drop_hint": "Drop a PDF here or click to choose",
        "pick_task_first": "Choose a task first.", "pdf_only": "Only PDF files are accepted.",
        "uploading": "Uploading", "uploaded": "File uploaded.", "upload_error": "Could not upload the file.",
        "open": "Open", "download": "Download", "files": "Files",
    },
}


def pick_language(accept_language: Optional[str]) -> str:
    """Согласование контента: выбираем язык по заголовку Accept-Language (с учётом q)."""
    if not accept_language:
        return DEFAULT_LANG
    candidates = []
    for position, part in enumerate(accept_language.split(",")):
        tag, _, params = part.strip().partition(";")
        q = 1.0
        params = params.strip()
        if params.startswith("q="):
            try:
                q = float(params[2:])
            except ValueError:
                q = 0.0
        if tag and q > 0:
            candidates.append((-q, position, tag.strip().lower().split("-")[0]))
    for _, _, lang in sorted(candidates):
        if lang in SUPPORTED_LANGS:
            return lang
    return DEFAULT_LANG