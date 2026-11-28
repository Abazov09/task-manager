from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.api.tasks import router
from app.api import projects, users
from app.db.session import engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    await engine.dispose()


app = FastAPI(title='Task Manager API', version='1.0.0', lifespan=lifespan)
app.include_router(router)

app.include_router(projects.router)
app.include_router(users.router)
