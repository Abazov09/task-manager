async def test_create_project(client, auth):
    response = await client.post('/api/v1/projects', headers=auth,
                                 json={'title': 'New project'})
    assert response.status_code == 201
    assert response.json()['title'] == 'New project'


async def test_list_projects(client, auth, project):
    response = await client.get('/api/v1/projects', headers=auth)
    assert response.status_code == 200
    assert response.json()['total'] == 1
    assert response.json()['items'][0]['id'] == project['id']


async def test_foreign_project(client, account, project):
    _, other = await account('other@example.com')
    response = await client.get(f'/api/v1/projects/{project["id"]}', headers=other)
    assert response.status_code == 403
