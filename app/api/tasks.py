from typing import Annotated
from fastapi import APIRouter, Depends, Response
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_session
from app.schemas.task import TaskCreate, TaskRead
from app.services.tasks import TaskService

router = APIRouter(prefix='/api/v1/tasks', tags=['Tasks'])
Session = Annotated[AsyncSession, Depends(get_session)]


@router.get('', response_model=list[TaskRead])
async def list_tasks(session: Session):
    return await TaskService(session).list()


@router.get('/{task_id}', response_model=TaskRead)
async def get_task(task_id: int, session: Session):
    return await TaskService(session).get(task_id)


@router.post('', response_model=TaskRead, status_code=201)
async def create_task(data: TaskCreate, session: Session):
    return await TaskService(session).create(data)


@router.put('/{task_id}', response_model=TaskRead)
async def update_task(task_id: int, data: TaskCreate, session: Session):
    return await TaskService(session).update(task_id, data)


@router.delete('/{task_id}', status_code=204)
async def delete_task(task_id: int, session: Session):
    await TaskService(session).delete(task_id)
    return Response(status_code=204)
