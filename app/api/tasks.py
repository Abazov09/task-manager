from typing import Literal
from fastapi import APIRouter, Query, Response
from app.api.deps import Session, CurrentUser
from app.schemas.relations import Page, CommentCreate, CommentRead
from app.schemas.task import TaskCreate, TaskRead, TaskPage, TaskStatus

from app.services import task_operations as service

router = APIRouter(prefix='/api/v1/tasks', tags=['Tasks'])


@router.get('', response_model=TaskPage)
async def list_tasks(session: Session, user: CurrentUser, page: int = Query(1, ge=1),
                     size: int = Query(10, ge=1, le=100), status: TaskStatus | None = None,
                     project_id: int | None = Query(None, gt=0), tag: str | None = None,
                     sort_by: Literal['id', 'title', 'created_at', 'updated_at'] = 'id',
                     order: Literal['asc', 'desc'] = 'asc'):
    return await service.list_tasks(session, user, page, size, status, project_id, tag, sort_by, order)


@router.get('/{task_id}', response_model=TaskRead)
async def get_task(task_id: int, session: Session, user: CurrentUser):
    return await service.get_task(task_id, session, user)


@router.put('/{task_id}', response_model=TaskRead)
async def update_task(task_id: int, data: TaskCreate, session: Session, user: CurrentUser):
    return await service.update_task(task_id, data, session, user)


@router.delete('/{task_id}', status_code=204)
async def delete_task(task_id: int, session: Session, user: CurrentUser):
    await service.delete_task(task_id, session, user)
    return Response(status_code=204)


@router.post('/{task_id}/comments', response_model=CommentRead, status_code=201)
async def create_comment(task_id: int, data: CommentCreate, session: Session, user: CurrentUser):
    return await service.create_comment(task_id, data, session, user)


@router.get('/{task_id}/comments', response_model=Page[CommentRead])
async def list_comments(task_id: int, session: Session, user: CurrentUser, page: int = Query(1, ge=1),
                        size: int = Query(10, ge=1, le=100)):
    return await service.list_comments(task_id, session, user, page, size)
