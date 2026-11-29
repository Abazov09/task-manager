"""Add task status and timestamps."""
from alembic import op
import sqlalchemy as sa

revision = '0002'
down_revision = '0001'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('tasks', recreate='always' if op.get_bind().dialect.name == 'sqlite' else 'auto') as batch:
        batch.add_column(sa.Column('status', sa.String(20),
                                   nullable=False, server_default='todo'))
        batch.add_column(sa.Column('created_at', sa.DateTime(),
                                   nullable=False, server_default=sa.func.now()))
        batch.add_column(sa.Column('updated_at', sa.DateTime(),
                                   nullable=False, server_default=sa.func.now()))


def downgrade():
    with op.batch_alter_table('tasks', recreate='always' if op.get_bind().dialect.name == 'sqlite' else 'auto') as batch:
        batch.drop_column('updated_at')
        batch.drop_column('created_at')
        batch.drop_column('status')
