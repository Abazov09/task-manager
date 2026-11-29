from fastapi import HTTPException
from app.services.access import require_project, visible_projects
from app.models import Project, User
from app.services.tasks import TaskService

from app.repositories.entities import ProjectRepository


async def create_project(data, session, user):
    repository = ProjectRepository(session)
    project = Project(owner_id=user.id, **data.model_dump())
    repository.add(project)
    await repository.commit()
    return project


async def list_projects(session, user, page, size):
    repository = ProjectRepository(session)
    items, total = await repository.page(visible_projects(user), page, size)
    return dict(items=items, total=total, page=page, size=size, pages=(total + size - 1) // size)


async def get_project(project_id, session, user):
    return await require_project(project_id, session, user)


async def update_project(project_id, data, session, user):
    repository = ProjectRepository(session)
    project = await require_project(project_id, session, user, owner_only=True)
    for key, value in data.model_dump().items():
        setattr(project, key, value)
    await repository.commit()
    return project


async def delete_project(project_id, session, user):
    repository = ProjectRepository(session)
    project = await require_project(project_id, session, user, owner_only=True)
    await repository.delete(project)
    await repository.commit()
    return None


async def add_member(project_id, user_id, session, user):
    repository = ProjectRepository(session)
    project = await require_project(project_id, session, user, owner_only=True)
    target = await repository.get(User, user_id)
    if target is None or target.email is None:
        raise HTTPException(404, 'User not found')
    existing = await repository.member(project_id, user_id)
    if existing is None and project.owner_id != user_id:
        await repository.add_member(project_id, user_id)
        await repository.commit()
    return None


async def remove_member(project_id, user_id, session, user):
    repository = ProjectRepository(session)
    await require_project(project_id, session, user, owner_only=True)
    await repository.remove_member(project_id, user_id)
    await repository.commit()
    return None


async def create_task(project_id, data, session, user):
    await require_project(project_id, session, user)
    return await TaskService(session).create(project_id, data, creator_id=user.id)
