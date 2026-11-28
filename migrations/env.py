import os
from alembic import context
from dotenv import load_dotenv
from sqlalchemy import create_engine, pool
from sqlalchemy.engine import make_url
from app.db.base import Base
from app.models.task import Task  # register model metadata

load_dotenv()
url = make_url(os.getenv('DATABASE_URL', 'sqlite+aiosqlite:///./app.db'))
# Alembic uses the synchronous SQLite driver; the API remains asynchronous.
url = url.set(drivername='sqlite')
target_metadata = Base.metadata

if context.is_offline_mode():
    context.configure(url=url, target_metadata=target_metadata,
                      literal_binds=True, render_as_batch=True)
    with context.begin_transaction():
        context.run_migrations()
else:
    engine = create_engine(url, poolclass=pool.NullPool)
    with engine.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata,
                          render_as_batch=True, compare_type=True)
        with context.begin_transaction():
            context.run_migrations()
    engine.dispose()
