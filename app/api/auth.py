from fastapi import APIRouter, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from starlette.concurrency import run_in_threadpool
from app.api.deps import Session, unauthorized, user_from_token
from app.core.security import hash_password, verify_password, token_pair
from app.models import User
from app.schemas.auth import Register, Login, Refresh, Profile, TokenPair

router = APIRouter(prefix='/api/v1/auth', tags=['Auth'])


@router.post('/register', response_model=Profile, status_code=201)
async def register(data: Register, session: Session):
    email = data.email.lower()
    if await session.scalar(select(User).where(User.email == email)) is not None:
        raise HTTPException(409, 'Email already registered')
    user = User(name=data.name, email=email, role='user',
                password_hash=await run_in_threadpool(hash_password, data.password))
    session.add(user)
    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise HTTPException(409, 'Email already registered')
    return user


@router.post('/login', response_model=TokenPair)
async def login(data: Login, session: Session):
    user = await session.scalar(select(User).where(User.email == data.email.lower()))
    if user is None or not user.password_hash or not await run_in_threadpool(
            verify_password, data.password, user.password_hash):
        raise unauthorized()
    return token_pair(user.id)


@router.post('/refresh', response_model=TokenPair)
async def refresh(data: Refresh, session: Session):
    user = await user_from_token(data.refresh_token, 'refresh', session)
    return token_pair(user.id)
