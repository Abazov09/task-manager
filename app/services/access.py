import jwt
from fastapi import HTTPException
from app.core.security import decode_token
from app.models import User, Project
from app.repositories.entities import ProjectRepository, UserRepository


def unauthorized():
    return HTTPException(401, 'Invalid or missing token', headers={'WWW-Authenticate': 'Bearer'})


async def user_from_token(token, kind, session):
    try:
        user_id = decode_token(token, kind)
    except (jwt.InvalidTokenError, ValueError, TypeError):
        raise unauthorized()
    user = await UserRepository(session).get(User, user_id)
    if user is None or user.password_hash is None or user.email is None:
        raise unauthorized()
    return user


def visible_projects(user):
    return ProjectRepository.visible_ids(user.id, user.role == 'admin')


async def require_project(project_id, session, user, owner_only=False):
    project = await ProjectRepository(session).get(Project, project_id)
    if project is None:
        raise HTTPException(404, 'Project not found')
    if user.role == 'admin' or project.owner_id == user.id:
        return project
    if not owner_only:
        member = await ProjectRepository(session).member(project_id, user.id)
        if member is not None:
            return project
    raise HTTPException(403, 'Forbidden')
