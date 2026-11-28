from typing import Annotated, Literal
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_session
from app.models import Comment, User
from app.schemas.relations import Page, CommentCreate, CommentRead
from app.schemas.task import TaskCreate, TaskRead, TaskPage, TaskStatus
from app.services.tasks import TaskService

router = APIRouter(prefix='/api/v1/tasks', tags=['Tasks'])
Session = Annotated[AsyncSession, Depends(get_session)]


@router.get('', response_model=TaskPage)
async def list_tasks(session: Session, page: int = Query(1, ge=1),
                     size: int = Query(10, ge=1, le=100), status: TaskStatus | None = None,
                     project_id: int | None = Query(None, gt=0), tag: str | None = None,
                     sort_by: Literal['id', 'title', 'created_at', 'updated_at'] = 'id',
                     order: Literal['asc', 'desc'] = 'asc'):
    return await TaskService(session).list(page, size, status, project_id, tag, sort_by, order)


@router.get('/{task_id}', response_model=TaskRead)
async def get_task(task_id: int, session: Session):
    return await TaskService(session).get(task_id)


@router.put('/{task_id}', response_model=TaskRead)
async def update_task(task_id: int, data: TaskCreate, session: Session):
    return await TaskService(session).update(task_id, data)


@router.delete('/{task_id}', status_code=204)
async def delete_task(task_id: int, session: Session):
    await TaskService(session).delete(task_id)
    return Response(status_code=204)


@router.post('/{task_id}/comments', response_model=CommentRead, status_code=201)
async def create_comment(task_id: int, data: CommentCreate, session: Session):
    await TaskService(session).get(task_id)
    if await session.get(User, data.user_id) is None:
        raise HTTPException(404, 'User not found')
    comment = Comment(task_id=task_id, **data.model_dump())
    session.add(comment)
    await session.commit()
    return comment


@router.get('/{task_id}/comments', response_model=Page[CommentRead])
async def list_comments(task_id: int, session: Session, page: int = Query(1, ge=1),
                        size: int = Query(10, ge=1, le=100)):
    await TaskService(session).get(task_id)
    query = select(Comment).where(Comment.task_id == task_id).order_by(Comment.id)
    total = await session.scalar(select(func.count(Comment.id)).where(Comment.task_id == task_id))
    items = (await session.scalars(query.offset((page - 1) * size).limit(size))).all()
    return dict(items=items, total=total, page=page, size=size,
                pages=(total + size - 1) // size)
