from sqlalchemy import func, select
from sqlalchemy.orm import selectinload
from app.models import Task, Tag
from app.repositories.base import Repository


class TaskRepository(Repository):
    async def list(self, page, size, status, project_id, tag, sort_by, order, visible):
        filters = [Task.project_id.in_(visible)]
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
        return items, total

    async def get_task(self, task_id: int):
        query = select(Task).where(Task.id == task_id).options(selectinload(Task.tags))
        task = await self.session.scalar(query)
        return task

    async def resolve_tags(self, names):
        unique = list(dict.fromkeys(names))
        existing = {tag.name: tag for tag in (await self.session.scalars(
            select(Tag).where(Tag.name.in_(unique)))).all()}
        return [existing[name] if name in existing else Tag(name=name) for name in unique]
