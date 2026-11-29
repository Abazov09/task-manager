from fastapi import APIRouter
from app.api.deps import Session, CurrentUser
from app.schemas.auth import Profile, ProfileUpdate, RoleUpdate

from app.services import users as service

router = APIRouter(prefix='/api/v1/users', tags=['Users'])


@router.get('/me', response_model=Profile)
async def get_me(user: CurrentUser):
    return await service.get_me(user)


@router.put('/me', response_model=Profile)
async def update_me(data: ProfileUpdate, session: Session, user: CurrentUser):
    return await service.update_me(data, session, user)


@router.put('/{user_id}/role', response_model=Profile)
async def update_role(user_id: int, data: RoleUpdate, session: Session, user: CurrentUser):
    return await service.update_role(user_id, data, session, user)
