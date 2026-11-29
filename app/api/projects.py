from fastapi import APIRouter, HTTPException, Query, Response
from sqlalchemy import func, select, insert, delete
from app.api.deps import Session, CurrentUser, require_project, visible_projects
from app.models import Project, User
from app.models.membership import project_members
from app.schemas.relations import Page, ProjectCreate, ProjectRead
from app.schemas.task import TaskCreate, TaskRead
from app.services.tasks import TaskService

router = APIRouter(prefix='/api/v1/projects', tags=['Projects'])


@router.post('', response_model=ProjectRead, status_code=201)
async def create_project(data: ProjectCreate, session: Session, user: CurrentUser):
    project = Project(owner_id=user.id, **data.model_dump())
    session.add(project)
    await session.commit()
    return project


@router.get('', response_model=Page[ProjectRead])
async def list_projects(session: Session, user: CurrentUser, page: int = Query(1, ge=1),
                        size: int = Query(10, ge=1, le=100)):
    condition = Project.id.in_(visible_projects(user))
    total = await session.scalar(select(func.count(Project.id)).where(condition))
    items = (await session.scalars(select(Project).where(condition).order_by(Project.id)
                                  .offset((page - 1) * size).limit(size))).all()
    return dict(items=items, total=total, page=page, size=size, pages=(total + size - 1) // size)


@router.get('/{project_id}', response_model=ProjectRead)
async def get_project(project_id: int, session: Session, user: CurrentUser):
    return await require_project(project_id, session, user)


@router.put('/{project_id}', response_model=ProjectRead)
async def update_project(project_id: int, data: ProjectCreate, session: Session, user: CurrentUser):
    project = await require_project(project_id, session, user, owner_only=True)
    for key, value in data.model_dump().items():
        setattr(project, key, value)
    await session.commit()
    return project


@router.delete('/{project_id}', status_code=204)
async def delete_project(project_id: int, session: Session, user: CurrentUser):
    project = await require_project(project_id, session, user, owner_only=True)
    await session.delete(project)
    await session.commit()
    return Response(status_code=204)


@router.put('/{project_id}/members/{user_id}', status_code=204)
async def add_member(project_id: int, user_id: int, session: Session, user: CurrentUser):
    project = await require_project(project_id, session, user, owner_only=True)
    target = await session.get(User, user_id)
    if target is None or target.email is None:
        raise HTTPException(404, 'User not found')
    existing = await session.scalar(select(project_members.c.user_id).where(
        project_members.c.project_id == project_id, project_members.c.user_id == user_id))
    if existing is None and project.owner_id != user_id:
        await session.execute(insert(project_members).values(project_id=project_id, user_id=user_id))
        await session.commit()
    return Response(status_code=204)


@router.delete('/{project_id}/members/{user_id}', status_code=204)
async def remove_member(project_id: int, user_id: int, session: Session, user: CurrentUser):
    await require_project(project_id, session, user, owner_only=True)
    await session.execute(delete(project_members).where(project_members.c.project_id == project_id,
                                                        project_members.c.user_id == user_id))
    await session.commit()
    return Response(status_code=204)


@router.post('/{project_id}/tasks', response_model=TaskRead, status_code=201)
async def create_task(project_id: int, data: TaskCreate, session: Session, user: CurrentUser):
    await require_project(project_id, session, user)
    return await TaskService(session).create(project_id, data, creator_id=user.id)
