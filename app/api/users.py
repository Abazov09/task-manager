from fastapi import APIRouter, HTTPException
from app.api.deps import Session, CurrentUser
from app.models import User
from app.schemas.auth import Profile, ProfileUpdate, RoleUpdate

router = APIRouter(prefix='/api/v1/users', tags=['Users'])


@router.get('/me', response_model=Profile)
async def get_me(user: CurrentUser):
    return user


@router.put('/me', response_model=Profile)
async def update_me(data: ProfileUpdate, session: Session, user: CurrentUser):
    user.name = data.name
    await session.commit()
    return user


@router.put('/{user_id}/role', response_model=Profile)
async def update_role(user_id: int, data: RoleUpdate, session: Session, user: CurrentUser):
    if user.role != 'admin':
        raise HTTPException(403, 'Forbidden')
    target = await session.get(User, user_id)
    if target is None or target.email is None:
        raise HTTPException(404, 'User not found')
    target.role = data.role
    await session.commit()
    return target
