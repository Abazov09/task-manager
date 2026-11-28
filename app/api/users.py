from fastapi import APIRouter
from app.api.tasks import Session
from app.models import User
from app.schemas.relations import UserCreate, UserRead

router = APIRouter(prefix='/api/v1/users', tags=['Users'])


@router.post('', response_model=UserRead, status_code=201)
async def create_user(data: UserCreate, session: Session):
    user = User(**data.model_dump())
    session.add(user)
    await session.commit()
    return user
