from math import ceil
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import Task, Project
from app.schemas.task import TaskCreate
from app.services.access import visible_projects
from app.repositories.tasks import TaskRepository


class TaskService:
    def __init__(self, session: AsyncSession):
        self.repository = TaskRepository(session)

    async def list(self, page, size, status, project_id, tag, sort_by, order, user):
        items, total = await self.repository.list(page, size, status, project_id,
                                                 tag, sort_by, order, visible_projects(user))
        return dict(items=items, total=total, page=page, size=size, pages=ceil(total / size))

    async def get(self, task_id: int):
        task = await self.repository.get_task(task_id)
        if task is None:
            raise HTTPException(404, 'Task not found')
        return task

    async def create(self, project_id: int, data: TaskCreate, creator_id: int):
        if await self.repository.get(Project, project_id) is None:
            raise HTTPException(404, 'Project not found')
        task = Task(project_id=project_id, creator_id=creator_id, **data.model_dump(exclude={'tags'}))
        task.tags = await self.repository.resolve_tags(data.tags)
        self.repository.add(task)
        await self.repository.commit()
        await self.repository.refresh(task, attribute_names=['created_at', 'updated_at', 'tags'])
        return task

    async def update(self, task_id: int, data: TaskCreate):
        task = await self.get(task_id)
        tags = await self.repository.resolve_tags(data.tags)
        for key, value in data.model_dump(exclude={'tags'}).items():
            setattr(task, key, value)
        task.tags = tags
        await self.repository.commit()
        await self.repository.refresh(task, attribute_names=['created_at', 'updated_at', 'tags'])
        return task

    async def delete(self, task_id: int):
        task = await self.get(task_id)
        await self.repository.delete(task)
        await self.repository.commit()
