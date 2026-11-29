from fastapi import APIRouter
from app.api.deps import Session
from app.schemas.auth import Register, Login, Refresh, Profile, TokenPair

from app.services import auth as service

router = APIRouter(prefix='/api/v1/auth', tags=['Auth'])


@router.post('/register', response_model=Profile, status_code=201)
async def register(data: Register, session: Session):
    return await service.register(data, session)


@router.post('/login', response_model=TokenPair)
async def login(data: Login, session: Session):
    return await service.login(data, session)


@router.post('/refresh', response_model=TokenPair)
async def refresh(data: Refresh, session: Session):
    return await service.refresh(data, session)
