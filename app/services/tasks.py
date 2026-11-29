from math import ceil
from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.models import Task, Tag, Project
from app.schemas.task import TaskCreate
from app.api.deps import visible_projects


class TaskService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list(self, page, size, status, project_id, tag, sort_by, order, user):
        filters = [Task.project_id.in_(visible_projects(user))]
        if status is not None:
            filters.append(Task.status == status)
        if project_id is not None:
            filters.append(Task.project_id == project_id)
        if tag is not None:
            filters.append(Task.tags.any(Tag.name == tag))
        total = await self.session.scalar(select(func.count(Task.id)).where(*filters))
        column = {'id': Task.id, 'title': Task.title, 'created_at': Task.created_at,
                  'updated_at': Task.updated_at}[sort_by]
        ordering = column.desc() if order == 'desc' else column.asc()
        query = (select(Task).where(*filters).options(selectinload(Task.tags))
                 .order_by(ordering, Task.id).offset((page - 1) * size).limit(size))
        items = (await self.session.scalars(query)).all()
        return dict(items=items, total=total, page=page, size=size, pages=ceil(total / size))

    async def get(self, task_id: int):
        query = select(Task).where(Task.id == task_id).options(selectinload(Task.tags))
        task = await self.session.scalar(query)
        if task is None:
            raise HTTPException(404, 'Task not found')
        return task

    async def resolve_tags(self, names):
        unique = list(dict.fromkeys(names))
        existing = {tag.name: tag for tag in (await self.session.scalars(
            select(Tag).where(Tag.name.in_(unique)))).all()}
        return [existing[name] if name in existing else Tag(name=name) for name in unique]

    async def create(self, project_id: int, data: TaskCreate, creator_id: int):
        if await self.session.get(Project, project_id) is None:
            raise HTTPException(404, 'Project not found')
        task = Task(project_id=project_id, creator_id=creator_id, **data.model_dump(exclude={'tags'}))
        task.tags = await self.resolve_tags(data.tags)
        self.session.add(task)
        await self.session.commit()
        await self.session.refresh(task, attribute_names=['created_at', 'updated_at', 'tags'])
        return task

    async def update(self, task_id: int, data: TaskCreate):
        task = await self.get(task_id)
        tags = await self.resolve_tags(data.tags)
        for key, value in data.model_dump(exclude={'tags'}).items():
            setattr(task, key, value)
        task.tags = tags
        await self.session.commit()
        await self.session.refresh(task, attribute_names=['created_at', 'updated_at', 'tags'])
        return task

    async def delete(self, task_id: int):
        task = await self.get(task_id)
        await self.session.delete(task)
        await self.session.commit()
