"""Add projects, users, tags and comments."""
from alembic import op
import sqlalchemy as sa

revision = '0003'
down_revision = '0002'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('users', sa.Column('id', sa.Integer(), primary_key=True),
                    sa.Column('name', sa.String(100), nullable=False))
    op.create_table('projects', sa.Column('id', sa.Integer(), primary_key=True),
                    sa.Column('title', sa.String(150), nullable=False),
                    sa.Column('description', sa.Text()),
                    sa.Column('owner_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=False))
    op.create_table('tags', sa.Column('id', sa.Integer(), primary_key=True),
                    sa.Column('name', sa.String(50), nullable=False, unique=True))
    op.add_column('tasks', sa.Column('project_id', sa.Integer(), nullable=True))
    # Preserve tasks from previous labs by assigning them to a legacy project.
    conn = op.get_bind()
    if conn.execute(sa.text('SELECT COUNT(*) FROM tasks')).scalar_one():
        conn.execute(sa.text("INSERT INTO users (id, name) VALUES (1, 'Legacy user')"))
        conn.execute(sa.text("INSERT INTO projects (id, title, owner_id) VALUES (1, 'Legacy tasks', 1)"))
        conn.execute(sa.text('UPDATE tasks SET project_id = 1'))
    if conn.dialect.name == 'postgresql':
        # Keep sequences aligned if legacy rows were inserted with explicit IDs.
        for table in ('users', 'projects'):
            conn.execute(sa.text(f"SELECT setval(pg_get_serial_sequence('{table}', 'id'), COALESCE(MAX(id), 1), COUNT(*) > 0) FROM {table}"))
    with op.batch_alter_table('tasks') as batch:
        batch.alter_column('project_id', existing_type=sa.Integer(), nullable=False)
        batch.create_foreign_key('fk_tasks_project', 'projects', ['project_id'], ['id'], ondelete='CASCADE')
    op.create_table('task_tags',
                    sa.Column('task_id', sa.Integer(), sa.ForeignKey('tasks.id', ondelete='CASCADE'), primary_key=True),
                    sa.Column('tag_id', sa.Integer(), sa.ForeignKey('tags.id', ondelete='CASCADE'), primary_key=True))
    op.create_table('comments', sa.Column('id', sa.Integer(), primary_key=True),
                    sa.Column('text', sa.Text(), nullable=False),
                    sa.Column('task_id', sa.Integer(), sa.ForeignKey('tasks.id', ondelete='CASCADE'), nullable=False),
                    sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=False))


def downgrade():
    op.drop_table('comments')
    op.drop_table('task_tags')
    with op.batch_alter_table('tasks') as batch:
        batch.drop_constraint('fk_tasks_project', type_='foreignkey')
        batch.drop_column('project_id')
    op.drop_table('tags')
    op.drop_table('projects')
    op.drop_table('users')
