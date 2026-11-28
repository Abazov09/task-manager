from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.api.tasks import router
from app.db.base import Base
from app.db.session import engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()


app = FastAPI(title='Task Manager API', version='1.0.0', lifespan=lifespan)
app.include_router(router)
