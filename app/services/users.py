from fastapi import HTTPException
from app.models import User

from app.repositories.entities import UserRepository


async def get_me(user):
    return user


async def update_me(data, session, user):
    repository = UserRepository(session)
    user.name = data.name
    await repository.commit()
    return user


async def update_role(user_id, data, session, user):
    repository = UserRepository(session)
    if user.role != 'admin':
        raise HTTPException(403, 'Forbidden')
    target = await repository.get(User, user_id)
    if target is None or target.email is None:
        raise HTTPException(404, 'User not found')
    target.role = data.role
    await repository.commit()
    return target
