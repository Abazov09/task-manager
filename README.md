# Task Manager API

Система управления проектами и задачами. REST API поддерживает CRUD задач и проектов, участников, теги, комментарии, вложения и JWT-авторизацию. Ошибки возвращаются в едином формате.

## Технологии и окружение

Python 3.12, FastAPI, Pydantic Settings, SQLAlchemy 2 (async), Alembic, SQLite для локальных тестов, PostgreSQL 16, asyncpg, Argon2, PyJWT, Docker Compose, pytest, HTTPX, Ruff, GitHub Actions. Требуются Git и Docker с Compose; для локальной разработки — Python 3.12.

## Установка и локальный запуск

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
# Только для нового окружения, не перезаписывать существующий .env:
cp .env.example .env
# Сгенерировать ключ и вручную записать его в APP_SECRET_KEY в .env:
python -c 'import secrets; print(secrets.token_hex(32))'
python -m alembic upgrade head
python -m uvicorn app.main:app --reload
```

Swagger: http://127.0.0.1:8000/docs. Проверка состояния: http://127.0.0.1:8000/health.

## Переменные окружения

| Переменная | Назначение |
|---|---|
| DATABASE_URL | URL асинхронной БД; Compose переопределяет для PostgreSQL |
| APP_SECRET_KEY | Секрет JWT (не менее 32 байт), хранить только в .env |
| ACCESS_TOKEN_EXPIRE_MINUTES | Срок access-токена, 30 минут по умолчанию |
| REFRESH_TOKEN_EXPIRE_DAYS | Срок refresh-токена, 7 дней по умолчанию |
| UPLOAD_DIR | Каталог вложений |
| POSTGRES_PASSWORD | Пароль PostgreSQL для Compose, задать перед первым запуском |

## Примеры запросов

В Swagger зарегистрировать пользователя: POST `/api/v1/auth/register`, тело `{"name":"Student","email":"student@example.com","password":"DemoPassword123!"}`. Войти через POST `/api/v1/auth/login` с email и password. В Authorize вставить access_token без префикса Bearer.

- GET `/api/v1/users/me` — профиль.
- POST `/api/v1/projects` — `{"title":"Demo project"}`.
- POST `/api/v1/projects/{project_id}/tasks` — `{"title":"Demo task","status":"todo","tags":[]}`.
- GET `/api/v1/tasks/{task_id}` — получить задачу.
- POST `/api/v1/tasks/{task_id}/attachments` — загрузить файл (multipart/form-data).

## Проверки

```sh
python -m ruff check .
python -m pytest -v
python -m pytest --cov=app --cov-report=term-missing
```

Тесты используют отдельную временную SQLite и каталог вложений. Ruff проверяет критические ошибки синтаксиса и неопределённые имена (набор правил в ruff.toml).

## CI/CD и учебный деплой

`.github/workflows/ci.yml` запускает lint и test при push или pull request; build запускается после их успешного завершения. Образ собирается на runner, но не публикуется в registry. Деплой выполняется вручную на локальном сервере (учебная имитация CD):

1. Клонировать репозиторий и перейти на нужную ветку. Создать `.env` из `.env.example` только при первом запуске. Указать уникальный APP_SECRET_KEY и POSTGRES_PASSWORD (URL-safe, буквы/цифры/подчёркивание). Не менять пароль существующего тома без согласованной смены пароля в PostgreSQL.
2. Выполнить `docker compose up -d --build`.
3. Проверить `docker compose ps`, `docker compose exec api alembic current` и `curl -f http://127.0.0.1:8000/health`.
4. Открыть Swagger. Миграции применяются при старте контейнера API через `alembic upgrade head`.
5. При обновлении сделать резервную копию БД и вложений, получить проверенные изменения и повторить `docker compose up -d --build`.
6. Для остановки использовать `docker compose down` без `-v`: именованные тома сохраняются.

API привязан к localhost; PostgreSQL не публикует порт. Для публичного деплоя необходимы HTTPS, отдельные секреты, резервное копирование, управление доступом и безопасная конфигурация сервера. Не публиковать .env, БД, токены и пользовательские файлы. Автоматическое развёртывание в production не настроено.
