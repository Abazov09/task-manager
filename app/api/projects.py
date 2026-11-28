from fastapi import APIRouter, HTTPException, Query, Response
from sqlalchemy import func, select
from app.api.tasks import Session
from app.models import Project, User
from app.schemas.relations import Page, ProjectCreate, ProjectRead
from app.schemas.task import TaskCreate, TaskRead
from app.services.tasks import TaskService

router = APIRouter(prefix='/api/v1/projects', tags=['Projects'])


async def get_project_or_404(project_id, session):
    project = await session.get(Project, project_id)
    if project is None:
        raise HTTPException(404, 'Project not found')
    return project


async def check_owner(owner_id, session):
    if await session.get(User, owner_id) is None:
        raise HTTPException(404, 'User not found')


@router.post('', response_model=ProjectRead, status_code=201)
async def create_project(data: ProjectCreate, session: Session):
    await check_owner(data.owner_id, session)
    project = Project(**data.model_dump())
    session.add(project)
    await session.commit()
    return project


@router.get('', response_model=Page[ProjectRead])
async def list_projects(session: Session, page: int = Query(1, ge=1), size: int = Query(10, ge=1, le=100)):
    total = await session.scalar(select(func.count(Project.id)))
    items = (await session.scalars(select(Project).order_by(Project.id)
                                  .offset((page - 1) * size).limit(size))).all()
    return dict(items=items, total=total, page=page, size=size,
                pages=(total + size - 1) // size)


@router.get('/{project_id}', response_model=ProjectRead)
async def get_project(project_id: int, session: Session):
    return await get_project_or_404(project_id, session)


@router.put('/{project_id}', response_model=ProjectRead)
async def update_project(project_id: int, data: ProjectCreate, session: Session):
    project = await get_project_or_404(project_id, session)
    await check_owner(data.owner_id, session)
    for key, value in data.model_dump().items():
        setattr(project, key, value)
    await session.commit()
    return project


@router.delete('/{project_id}', status_code=204)
async def delete_project(project_id: int, session: Session):
    project = await get_project_or_404(project_id, session)
    await session.delete(project)
    await session.commit()
    return Response(status_code=204)


@router.post('/{project_id}/tasks', response_model=TaskRead, status_code=201)
async def create_task(project_id: int, data: TaskCreate, session: Session):
    return await TaskService(session).create(project_id, data)
