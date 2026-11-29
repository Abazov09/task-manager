from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from starlette.concurrency import run_in_threadpool
from app.services.access import unauthorized, user_from_token
from app.core.security import hash_password, verify_password, token_pair
from app.models import User

from app.repositories.entities import UserRepository


async def register(data, session):
    repository = UserRepository(session)
    email = data.email.lower()
    if await repository.by_email(email) is not None:
        raise HTTPException(409, 'Email already registered')
    user = User(name=data.name, email=email, role='user',
                password_hash=await run_in_threadpool(hash_password, data.password))
    repository.add(user)
    try:
        await repository.commit()
    except IntegrityError:
        await repository.rollback()
        raise HTTPException(409, 'Email already registered')
    return user


async def login(data, session):
    repository = UserRepository(session)
    user = await repository.by_email(data.email.lower())
    if user is None or not user.password_hash or not await run_in_threadpool(
            verify_password, data.password, user.password_hash):
        raise unauthorized()
    return token_pair(user.id)


async def refresh(data, session):
    user = await user_from_token(data.refresh_token, 'refresh', session)
    return token_pair(user.id)
