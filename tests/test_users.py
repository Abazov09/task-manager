async def test_current_user(client, auth):
    response = await client.get('/api/v1/users/me', headers=auth)
    assert response.status_code == 200
    assert response.json()['email'] == 'student@example.com'


async def test_without_token(client):
    response = await client.get('/api/v1/users/me')
    assert response.status_code == 401
