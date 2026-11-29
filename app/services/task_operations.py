from fastapi import HTTPException
from app.services.access import require_project
from app.models import Comment
from app.services.tasks import TaskService

from app.repositories.entities import CommentRepository


async def check_task(task_id, session, user, write=False, delete=False):
    task = await TaskService(session).get(task_id)
    project = await require_project(task.project_id, session, user)
    if write and user.role != 'admin' and project.owner_id != user.id and task.creator_id != user.id:
        if delete or user.role != 'manager':
            raise HTTPException(403, 'Forbidden')
    return task


async def list_tasks(session, user, page, size, status, project_id, tag, sort_by, order):
    return await TaskService(session).list(page, size, status, project_id, tag, sort_by, order, user)


async def get_task(task_id, session, user):
    return await check_task(task_id, session, user)


async def update_task(task_id, data, session, user):
    await check_task(task_id, session, user, write=True)
    return await TaskService(session).update(task_id, data)


async def delete_task(task_id, session, user):
    await check_task(task_id, session, user, write=True, delete=True)
    await TaskService(session).delete(task_id)
    return None


async def create_comment(task_id, data, session, user):
    repository = CommentRepository(session)
    await check_task(task_id, session, user)
    comment = Comment(task_id=task_id, user_id=user.id, **data.model_dump())
    repository.add(comment)
    await repository.commit()
    return comment


async def list_comments(task_id, session, user, page, size):
    repository = CommentRepository(session)
    await check_task(task_id, session, user)
    items, total = await repository.page(task_id, page, size)
    return dict(items=items, total=total, page=page, size=size, pages=(total + size - 1) // size)
