from typing import Annotated
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select, or_
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_session
from app.core.security import decode_token
from app.models import User, Project
from app.models.membership import project_members

Session = Annotated[AsyncSession, Depends(get_session)]
bearer = HTTPBearer(auto_error=False)


def unauthorized():
    return HTTPException(401, 'Invalid or missing token', headers={'WWW-Authenticate': 'Bearer'})


async def user_from_token(token, kind, session):
    try:
        user_id = decode_token(token, kind)
    except (jwt.InvalidTokenError, ValueError, TypeError):
        raise unauthorized()
    user = await session.get(User, user_id)
    if user is None or user.password_hash is None or user.email is None:
        raise unauthorized()
    return user


async def get_current_user(session: Session,
        credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)]):
    if credentials is None:
        raise unauthorized()
    return await user_from_token(credentials.credentials, 'access', session)


CurrentUser = Annotated[User, Depends(get_current_user)]


def visible_projects(user):
    if user.role == 'admin':
        return select(Project.id)
    return select(Project.id).where(or_(Project.owner_id == user.id,
        Project.id.in_(select(project_members.c.project_id).where(project_members.c.user_id == user.id))))


async def require_project(project_id, session, user, owner_only=False):
    project = await session.get(Project, project_id)
    if project is None:
        raise HTTPException(404, 'Project not found')
    if user.role == 'admin' or project.owner_id == user.id:
        return project
    if not owner_only:
        member = await session.scalar(select(project_members.c.user_id).where(
            project_members.c.project_id == project_id, project_members.c.user_id == user.id))
        if member is not None:
            return project
    raise HTTPException(403, 'Forbidden')
