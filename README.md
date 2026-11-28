# Task Manager API — ЛР № 2
Python 3.11+, FastAPI, Pydantic, SQLAlchemy 2, SQLite, aiosqlite.

```bash
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
python -m uvicorn app.main:app --reload
```
Swagger: http://127.0.0.1:8000/docs

POST /api/v1/tasks: {"title":"Проверка базы данных","description":"Данные сохраняются"}.
GET /api/v1/tasks после перезапуска должен вернуть созданную задачу.
Файл app.db создаётся при первом запуске. На ЛР № 3 создание схемы заменяется миграциями Alembic.
