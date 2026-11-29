import asyncio
from app.core.config import get_settings
from alembic import context
from sqlalchemy import create_engine, pool
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import create_async_engine
from app.db.base import Base
import app.models  # register all model metadata

url = make_url(get_settings().database_url)
is_sqlite = url.get_backend_name() == 'sqlite'
if is_sqlite:
    url = url.set(drivername='sqlite')
target_metadata = Base.metadata


def migrate(connection):
    context.configure(connection=connection, target_metadata=target_metadata,
                      render_as_batch=is_sqlite, compare_type=True)
    with context.begin_transaction():
        context.run_migrations()


async def migrate_async():
    engine = create_async_engine(url, poolclass=pool.NullPool)
    try:
        async with engine.connect() as connection:
            await connection.run_sync(migrate)
    finally:
        await engine.dispose()


if context.is_offline_mode():
    context.configure(url=url, target_metadata=target_metadata,
                      literal_binds=True, render_as_batch=is_sqlite)
    with context.begin_transaction():
        context.run_migrations()
elif is_sqlite:
    engine = create_engine(url, poolclass=pool.NullPool)
    with engine.begin() as connection:
        migrate(connection)
    engine.dispose()
else:
    asyncio.run(migrate_async())
