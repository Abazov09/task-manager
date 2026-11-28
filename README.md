# Task Manager API — ЛР № 3
Python 3.11+, FastAPI, SQLAlchemy, SQLite, Alembic.

```bash
source .venv/bin/activate
python -m pip install -r requirements.txt
```
Для существующей базы ЛР 2 (таблица tasks с id, title, description, без alembic_version): остановить сервер, сделать резервную копию `cp app.db app-lab02-backup.db`, затем `python -m alembic stamp 0001`. Для новой пустой базы stamp НЕ выполнять.

```bash
python -m alembic upgrade head
python -m alembic current
python -m uvicorn app.main:app --reload
```
Swagger: http://127.0.0.1:8000/docs
POST /api/v1/tasks: {"title":"Проверка миграций","status":"in_progress"}.
Откат (остановить сервер): `python -m alembic downgrade -1`; восстановление: `python -m alembic upgrade head`. Откат удаляет значения новых полей; выполнять на учебной базе после резервного копирования.
