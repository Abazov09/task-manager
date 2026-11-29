async def test_attachment_lifecycle(client, auth, task, tmp_path):
    url = f'/api/v1/tasks/{task["id"]}/attachments'
    response = await client.post(url, headers=auth,
                                 files={'file': ('test.txt', b'hello', 'text/plain')})
    assert response.status_code == 201
    item = response.json()
    assert item['size'] == 5
    assert len(list((tmp_path / 'uploads').iterdir())) == 1
    response = await client.get(url, headers=auth)
    assert response.status_code == 200
    assert response.json()[0]['id'] == item['id']
    url = f'/api/v1/attachments/{item["id"]}'
    response = await client.get(url, headers=auth)
    assert response.status_code == 200
    assert response.content == b'hello'
    assert (await client.delete(url, headers=auth)).status_code == 204
    assert (await client.get(url, headers=auth)).status_code == 404
    assert not list((tmp_path / 'uploads').iterdir())


async def test_forbidden_file(client, auth, task):
    response = await client.post(f'/api/v1/tasks/{task["id"]}/attachments',
                                 headers=auth, files={'file': ('bad.exe', b'hello', 'text/plain')})
    assert response.status_code == 415


async def test_large_file(client, auth, task):
    response = await client.post(f'/api/v1/tasks/{task["id"]}/attachments',
                                 headers=auth, files={'file': ('big.txt', b'A' * (6 * 1024 * 1024), 'text/plain')})
    assert response.status_code == 413
