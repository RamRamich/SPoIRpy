Task Manager — сервис управления задачами для игровых команд

Веб-приложение для управления проектами и задачами в небольших командах 
(геймдев, геймджемы, учебные проекты). Реализована аутентификация по паролю, 
хранение сессий в БД, загрузка PDF-файлов, роли и права доступа.

Быстрый запуск
1. Клонировать репозиторий
bash
git clone https://github.com/RamRamich/SPoIRpy.git
cd task-manager
2. Создать .env из шаблона
bash
cp .env.example .env
При необходимости отредактируйте .env (ключи, пароли, лимиты).

3. Запустить Docker Compose
bash
docker compose up --build
Первый запуск займёт ~2–3 минуты (сборка образа + инициализация MySQL).

4. Открыть в браузере
Веб-интерфейс: http://localhost/

Swagger UI (API): http://localhost/docs

5. Зарегистрироваться и войти
На главной странице заполните форму Регистрация.

После создания аккаунта войдите через форму Вход.

Создайте проект и задачи, загружайте PDF через drag&drop на карточку задачи.

Стек

- Backend: Python 3.11, FastAPI, SQLModel, Uvicorn
- БД: MySQL 8.4
- Frontend: Jinja2, ванильный JS, CSS (темы: светлая/тёмная/для дальтоников)
- Инфраструктура: Docker, Docker Compose, Nginx (reverse-proxy)

Структура проекта
 
├── app/
│   ├── main.py              # Точка входа FastAPI
│   ├── config.py            # Настройки через .env
│   ├── db.py                # Подключение к MySQL
│   ├── models.py            # SQLModel-сущности
│   ├── crud.py              # Работа с БД (только запросы)
│   ├── deps.py              # Зависимости FastAPI
│   ├── security.py          # Хэширование паролей, токены
│   ├── i18n.py              # Локализация RU/EN
│   ├── ui.py                # Контекст Jinja2
│   ├── templating.py        # Jinja2Templates
│   ├── services/            # Бизнес-логика
│   │   ├── auth.py
│   │   ├── session.py
│   │   ├── project.py
│   │   ├── task.py
│   │   └── file.py
│   └── routers/
│       ├── pages.py         # HTML-страницы
│       ├── preferences.py   # Смена темы/языка
│       ├── auth.py          # Логин, регистрация, выход
│       ├── api_projects.py
│       ├── api_tasks.py
│       ├── api_files.py
│       └── api_users.py
├── templates/               # Jinja2-шаблоны
├── static/                  # CSS/JS
├── files/                   # Загруженные PDF (volume)
├── init.sql                 # DDL + начальные данные
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
└── .env.example