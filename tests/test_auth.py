async def test_registration(client):
    response = await client.post('/api/v1/auth/register', json={
        'name': 'Student', 'email': 'student@example.com',
        'password': 'TestPassword123!'})
    assert response.status_code == 201
    assert response.json()['role'] == 'user'
    assert 'password_hash' not in response.json()


async def test_login(client, auth):
    response = await client.post('/api/v1/auth/login', json={
        'email': 'student@example.com', 'password': 'TestPassword123!'})
    assert response.status_code == 200
    assert response.json()['access_token']
    assert response.json()['refresh_token']


async def test_invalid_login(client, auth):
    response = await client.post('/api/v1/auth/login', json={
        'email': 'student@example.com', 'password': 'incorrect'})
    assert response.status_code == 401


async def test_refresh(client, auth):
    login = await client.post('/api/v1/auth/login', json={
        'email': 'student@example.com', 'password': 'TestPassword123!'})
    response = await client.post('/api/v1/auth/refresh', json={
        'refresh_token': login.json()['refresh_token']})
    assert response.status_code == 200
    assert response.json()['access_token']
