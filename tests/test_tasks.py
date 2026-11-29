async def test_create_task(client, auth, project):
    response = await client.post(f'/api/v1/projects/{project["id"]}/tasks',
                                 headers=auth, json={'title': 'New task'})
    assert response.status_code == 201
    assert response.json()['project_id'] == project['id']


async def test_get_task(client, auth, task):
    response = await client.get(f'/api/v1/tasks/{task["id"]}', headers=auth)
    assert response.status_code == 200
    assert response.json()['title'] == task['title']


async def test_update_task(client, auth, task):
    response = await client.put(f'/api/v1/tasks/{task["id"]}', headers=auth,
                                json={'title': 'Updated', 'status': 'done'})
    assert response.status_code == 200
    assert response.json()['status'] == 'done'
    assert response.json()['title'] == 'Updated'


async def test_delete_task(client, auth, task):
    url = f'/api/v1/tasks/{task["id"]}'
    assert (await client.delete(url, headers=auth)).status_code == 204
    assert (await client.get(url, headers=auth)).status_code == 404


async def test_missing_task(client, auth):
    assert (await client.get('/api/v1/tasks/99999', headers=auth)).status_code == 404


async def test_invalid_task(client, auth, project):
    response = await client.post(f'/api/v1/projects/{project["id"]}/tasks',
                                 headers=auth, json={'title': '', 'status': 'bad'})
    assert response.status_code == 422
