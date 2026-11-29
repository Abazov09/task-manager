import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import event
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from app.main import app
from app.db.base import Base
from app.db.session import get_session


@pytest.fixture
async def client(tmp_path, monkeypatch):
    monkeypatch.setenv('APP_SECRET_KEY', 'test-only-key-' + 'x' * 40)
    monkeypatch.setenv('UPLOAD_DIR', str(tmp_path / 'uploads'))
    engine = create_async_engine(f'sqlite+aiosqlite:///{tmp_path / "test.db"}')

    @event.listens_for(engine.sync_engine, 'connect')
    def foreign_keys(connection, record):
        cursor = connection.cursor()
        cursor.execute('PRAGMA foreign_keys=ON')
        cursor.close()

    sessions = async_sessionmaker(engine, expire_on_commit=False)
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    async def override_session():
        async with sessions() as session:
            yield session

    app.dependency_overrides[get_session] = override_session
    try:
        async with AsyncClient(transport=ASGITransport(app=app),
                               base_url='http://test') as http:
            yield http
    finally:
        app.dependency_overrides.pop(get_session, None)
        await engine.dispose()


@pytest.fixture
async def account(client):
    async def create(email='student@example.com'):
        credentials = {'email': email, 'password': 'TestPassword123!'}
        response = await client.post('/api/v1/auth/register',
                                     json={'name': 'Student', **credentials})
        assert response.status_code == 201, response.text
        user = response.json()
        response = await client.post('/api/v1/auth/login', json=credentials)
        assert response.status_code == 200, response.text
        return user, {'Authorization': 'Bearer ' + response.json()['access_token']}
    return create


@pytest.fixture
async def auth(account):
    return (await account())[1]


@pytest.fixture
async def project(client, auth):
    response = await client.post('/api/v1/projects', headers=auth,
                                 json={'title': 'Test project'})
    assert response.status_code == 201, response.text
    return response.json()


@pytest.fixture
async def task(client, auth, project):
    response = await client.post(f'/api/v1/projects/{project["id"]}/tasks',
                                 headers=auth, json={'title': 'Test task'})
    assert response.status_code == 201, response.text
    return response.json()
