from fastapi import APIRouter, Query, Response
from app.api.deps import Session, CurrentUser
from app.schemas.relations import Page, ProjectCreate, ProjectRead
from app.schemas.task import TaskCreate, TaskRead

from app.services import projects as service

router = APIRouter(prefix='/api/v1/projects', tags=['Projects'])


@router.post('', response_model=ProjectRead, status_code=201)
async def create_project(data: ProjectCreate, session: Session, user: CurrentUser):
    return await service.create_project(data, session, user)


@router.get('', response_model=Page[ProjectRead])
async def list_projects(session: Session, user: CurrentUser, page: int = Query(1, ge=1),
                        size: int = Query(10, ge=1, le=100)):
    return await service.list_projects(session, user, page, size)


@router.get('/{project_id}', response_model=ProjectRead)
async def get_project(project_id: int, session: Session, user: CurrentUser):
    return await service.get_project(project_id, session, user)


@router.put('/{project_id}', response_model=ProjectRead)
async def update_project(project_id: int, data: ProjectCreate, session: Session, user: CurrentUser):
    return await service.update_project(project_id, data, session, user)


@router.delete('/{project_id}', status_code=204)
async def delete_project(project_id: int, session: Session, user: CurrentUser):
    await service.delete_project(project_id, session, user)
    return Response(status_code=204)


@router.put('/{project_id}/members/{user_id}', status_code=204)
async def add_member(project_id: int, user_id: int, session: Session, user: CurrentUser):
    await service.add_member(project_id, user_id, session, user)
    return Response(status_code=204)


@router.delete('/{project_id}/members/{user_id}', status_code=204)
async def remove_member(project_id: int, user_id: int, session: Session, user: CurrentUser):
    await service.remove_member(project_id, user_id, session, user)
    return Response(status_code=204)


@router.post('/{project_id}/tasks', response_model=TaskRead, status_code=201)
async def create_task(project_id: int, data: TaskCreate, session: Session, user: CurrentUser):
    return await service.create_task(project_id, data, session, user)
