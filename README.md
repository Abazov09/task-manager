# Task Manager API — ЛР № 4
Python 3.11+, FastAPI, SQLAlchemy, SQLite, Alembic.

```bash
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m alembic upgrade head
python -m uvicorn app.main:app --reload
```
Swagger: http://127.0.0.1:8000/docs
Перед обновлением существующей БД ЛР 3 остановите сервер и сделайте резервную копию. Проверьте `python -m alembic current`: ожидается 0002. Если версия отсутствует, но схема соответствует 0002, после проверки таблиц выполните `python -m alembic stamp 0002`. Не выполняйте stamp для пустой БД.

1. POST /api/v1/users: {"name":"Student"}. Запомните ID.
2. POST /api/v1/projects: {"title":"Web API","owner_id":1}. Подставьте ID пользователя.
3. POST /api/v1/projects/{project_id}/tasks: {"title":"Backend","status":"in_progress","tags":["backend"]}.
4. Создайте вторую задачу со статусом todo и тегом frontend.
5. GET /api/v1/tasks?page=1&size=1&sort_by=created_at&order=desc
6. GET /api/v1/tasks?status=in_progress&tag=backend&project_id=1 (подставьте ID проекта).
7. POST /api/v1/tasks/{task_id}/comments: {"text":"Проверка связи","user_id":1}; затем GET того же URL.

Учебный маршрут создания пользователя временный; регистрация и контроль доступа появятся в ЛР 5. Старые задачи сохраняются в проекте Legacy tasks. Списки задач, проектов и комментариев возвращают items, total, page, size, pages; page >= 1, 1 <= size <= 100.
