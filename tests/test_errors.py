async def test_error_format_401(client):
    response = await client.get('/api/v1/users/me')
    assert response.status_code == 401
    assert response.headers['www-authenticate'] == 'Bearer'
    assert response.json()['error']['code'] == 'unauthorized'


async def test_error_format_404(client, auth):
    response = await client.get('/api/v1/tasks/99999', headers=auth)
    assert response.status_code == 404
    assert response.json() == {'error': {'code': 'not_found',
                                         'message': 'Task not found', 'details': {}}}


async def test_error_format_422(client):
    response = await client.post('/api/v1/auth/register', json={})
    assert response.status_code == 422
    error = response.json()['error']
    assert error['code'] == 'validation_error'
    assert error['details']
    assert 'field' in error['details'][0]
