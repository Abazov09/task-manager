from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from app.api.tasks import router
from app.api import projects, users, auth, attachments
from app.core.security import secret_key
from app.db.session import engine
from app.core.errors import install_error_handlers, ERROR_RESPONSES


@asynccontextmanager
async def lifespan(app: FastAPI):
    secret_key()
    yield
    await engine.dispose()


app = FastAPI(title='Task Manager API', version='1.0.0', lifespan=lifespan,
              responses=ERROR_RESPONSES)
install_error_handlers(app)
app.include_router(router)

app.include_router(projects.router)
app.include_router(users.router)
app.include_router(auth.router)

app.include_router(attachments.router)


@app.get('/health', tags=['Health'])
async def health():
    try:
        async with engine.connect() as connection:
            await connection.execute(text('SELECT 1'))
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=503, detail='Database unavailable') from exc
    return {'status': 'ok', 'database': 'ok'}
