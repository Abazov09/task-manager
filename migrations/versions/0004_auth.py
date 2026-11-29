"""Add authentication fields and project membership."""
from alembic import op
import sqlalchemy as sa

revision = '0004'
down_revision = '0003'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column('users', sa.Column('email', sa.String(254), nullable=True))
    op.add_column('users', sa.Column('password_hash', sa.String(255), nullable=True))
    op.add_column('users', sa.Column('role', sa.String(20), nullable=False, server_default='user'))
    op.create_index('ix_users_email', 'users', ['email'], unique=True)
    # SQLite permits adding a nullable REFERENCES column without rebuilding tasks.
    if op.get_bind().dialect.name == 'sqlite':
        op.execute('ALTER TABLE tasks ADD COLUMN creator_id INTEGER REFERENCES users(id)')
    else:
        op.add_column('tasks', sa.Column('creator_id', sa.Integer(), sa.ForeignKey('users.id')))
    op.create_table('project_members',
        sa.Column('project_id', sa.Integer(), sa.ForeignKey('projects.id', ondelete='CASCADE'), primary_key=True),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='CASCADE'), primary_key=True))


def downgrade():
    op.drop_table('project_members')
    # Alembic migration connection does not enable SQLite foreign keys.
    with op.batch_alter_table('tasks', recreate='always' if op.get_bind().dialect.name == 'sqlite' else 'auto') as batch:
        batch.drop_column('creator_id')
    op.drop_index('ix_users_email', table_name='users')
    with op.batch_alter_table('users', recreate='always' if op.get_bind().dialect.name == 'sqlite' else 'auto') as batch:
        batch.drop_column('role')
        batch.drop_column('password_hash')
        batch.drop_column('email')
