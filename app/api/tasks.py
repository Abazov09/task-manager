from fastapi import APIRouter, Response

from app.schemas.task import TaskCreate, TaskRead
from app.services.tasks import service

router = APIRouter(prefix='/api/v1/tasks', tags=['Tasks'])


@router.get('', response_model=list[TaskRead])
def list_tasks():
    return service.list()


@router.get('/{task_id}', response_model=TaskRead)
def get_task(task_id: int):
    return service.get(task_id)


@router.post('', response_model=TaskRead, status_code=201)
def create_task(data: TaskCreate):
    return service.create(data)


@router.put('/{task_id}', response_model=TaskRead)
def update_task(task_id: int, data: TaskCreate):
    return service.update(task_id, data)


@router.delete('/{task_id}', status_code=204)
def delete_task(task_id: int):
    service.delete(task_id)
    return Response(status_code=204)
