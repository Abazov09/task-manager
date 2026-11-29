from sqlalchemy.ext.asyncio import AsyncSession


class Repository:
    """Database access and transaction primitives shared by domain repositories."""
    def __init__(self, session: AsyncSession):
        self.session = session

    def add(self, entity):
        self.session.add(entity)

    async def get(self, model, key):
        return await self.session.get(model, key)

    async def scalar(self, statement):
        return await self.session.scalar(statement)

    async def scalars(self, statement):
        return await self.session.scalars(statement)

    async def execute(self, statement):
        return await self.session.execute(statement)

    async def delete(self, entity):
        await self.session.delete(entity)

    async def commit(self):
        await self.session.commit()

    async def rollback(self):
        await self.session.rollback()

    async def refresh(self, entity, **kwargs):
        await self.session.refresh(entity, **kwargs)
