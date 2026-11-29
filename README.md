# Task Manager API — ЛР № 8

Python 3.11+, FastAPI, SQLAlchemy 2, SQLite, Alembic, Argon2id, PyJWT.

## Запуск

```bash
source .venv/bin/activate
python -m pip install -r requirements.txt
# Для нового проекта: cp .env.example .env
# Для существующего проекта: добавить ключ один раз, не перезаписывая DATABASE_URL
python -c 'import secrets; print("APP_SECRET_KEY=" + secrets.token_hex(32))' >> .env
python -m alembic upgrade head
python -m uvicorn app.main:app --reload
```

Документация: http://127.0.0.1:8000/docs

Перед миграцией существующей базы остановите сервер, сделайте резервную копию и проверьте `python -m alembic current` (0003). Не используйте stamp для обхода миграции. Старые пользователи без email и хэша остаются в БД, но не могут войти; для демонстрации зарегистрируйте новый аккаунт и создайте новый проект.

## Проверка

- POST /api/v1/auth/register: `{"name":"Student","email":"student@example.com","password":"Lab5-Demo-Password"}` → 201.
- POST /api/v1/auth/login: email и password → 200, access_token и refresh_token.
- Нажать Authorize в Swagger и вставить только access_token, без префикса Bearer.
- GET /api/v1/users/me → 200; PUT /api/v1/users/me: `{"name":"Student Updated"}` → 200.
- POST /api/v1/projects: `{"title":"Auth demo","description":"Lab 5"}` → 201. Владелец определяется сервером.
- POST /api/v1/projects/{project_id}/tasks: `{"title":"JWT check","status":"todo","tags":["backend"]}` → 201.
- POST /api/v1/tasks/{task_id}/comments: `{"text":"Test"}` → 201. Автор определяется сервером.
- Без токена GET /api/v1/users/me → 401. Другой зарегистрированный пользователь при GET чужого проекта → 403.
- POST /api/v1/auth/refresh: `{"refresh_token":"..."}` → 200. Refresh-токен не подходит для защищённых маршрутов.
- Некорректный email при регистрации → 422.

## Роли и права

Регистрация всегда назначает user. Admin имеет доступ ко всем проектам и может изменять роли. Владелец проекта управляет проектом и участниками (PUT/DELETE /api/v1/projects/{project_id}/members/{user_id}). Участники могут читать проект и создавать задачи/комментарии; обычный участник изменяет свои задачи, manager также изменяет задачи других участников; удаление — автор задачи, владелец проекта или admin. Списки ограничены доступными проектами. Старые записи остаются у прежних владельцев; admin может просматривать их.

Первого администратора назначает оператор локальной БД после регистрации его учётной записи: `sqlite3 app.db "UPDATE users SET role='admin' WHERE email='admin@example.com' AND password_hash IS NOT NULL;"` (подставить фактический email). Это изменение данных, не схемы. Не публикуйте .env, базы, резервные копии и токены. Refresh-токены в учебной версии не отзываются до истечения срока; для production нужна ротация и отзыв.

## ЛР 6: вложения

После установки зависимостей выполнить `python -m alembic upgrade head`.
Войти через `/api/v1/auth/login`, авторизоваться в Swagger и создать свой проект и задачу.
Загрузить файл через POST `/api/v1/tasks/{task_id}/attachments` (multipart/form-data).
Разрешены TXT (UTF-8), PDF, PNG, JPG/JPEG до 5 МиБ; проверяются MIME и начальные байты.
GET `/api/v1/tasks/{task_id}/attachments` возвращает метаданные; GET `/api/v1/attachments/{id}` скачивает файл; DELETE удаляет вложение.
Файлы хранятся в UPLOAD_DIR (по умолчанию uploads), имена на диске случайные; БД хранит метаданные.
После загрузки в журнале Uvicorn появляется сообщение Attachment ... uploaded to task ... .
Проверка сигнатур не заменяет антивирус. При каскадном удалении задачи или проекта метаданные удаляются, но физические файлы могут остаться; для промышленной эксплуатации нужен сборщик сиротских файлов.

## Lab 07: tests

Install: `python -m pip install -r requirements-dev.txt`.
Run: `python -m pytest -v`.
Coverage: `python -m pytest --cov=app --cov-report=term-missing`.
Each test uses a separate temporary SQLite database and upload directory.

## ЛР 8: архитектура
Маршруты вызывают сервисы; сервисы используют репозитории для доступа к БД.
Настройки валидируются через pydantic-settings. Ошибки HTTP и валидации
возвращаются в формате {"error":{"code":"...","message":"...","details":{}}}.
Коды HTTP и заголовок WWW-Authenticate сохранены. Новых миграций нет.
Проверка: python -m pytest -v (19 прежних тестов и 3 новых).

## Lab 9 — Docker Compose and PostgreSQL

Keep the existing `.env` with an APP_SECRET_KEY of at least 32 bytes. Compose
sets DATABASE_URL explicitly, so the local SQLite file is not modified or imported.
For local development the database uses an internal-only default password; to
change it before first launch set POSTGRES_PASSWORD in `.env` to a URL-safe value
(letters/digits/underscore). Do not reuse this configuration in production.

```sh
docker compose up -d --build
docker compose ps
docker compose logs --tail=60 api
curl http://127.0.0.1:8000/health
docker compose exec api alembic current
docker compose exec db psql -U taskmanager -d taskmanager -c '\dt'
```

Swagger: http://127.0.0.1:8000/docs. Register a new test account and create a
project. Run `docker compose down` then `docker compose up -d` and verify the
same project is present. Named volumes retain database records and attachments.
Do not use `docker compose down -v` unless you intend to erase them.
