from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.task import Task
from app.schemas.task import TaskCreate


class TaskService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list(self):
        result = await self.session.scalars(select(Task).order_by(Task.id))
        return result.all()

    async def get(self, task_id: int):
        task = await self.session.get(Task, task_id)
        if task is None:
            raise HTTPException(404, 'Task not found')
        return task

    async def create(self, data: TaskCreate):
        task = Task(**data.model_dump())
        self.session.add(task)
        await self.session.commit()
        await self.session.refresh(task)
        return task

    async def update(self, task_id: int, data: TaskCreate):
        task = await self.get(task_id)
        for key, value in data.model_dump().items():
            setattr(task, key, value)
        await self.session.commit()
        await self.session.refresh(task)
        return task

    async def delete(self, task_id: int):
        task = await self.get(task_id)
        await self.session.delete(task)
        await self.session.commit()
