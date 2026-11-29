async def test_create_and_list_comments(client, auth, task):
    url = f'/api/v1/tasks/{task["id"]}/comments'
    response = await client.post(url, headers=auth, json={'text': 'Test comment'})
    assert response.status_code == 201
    response = await client.get(url, headers=auth)
    assert response.status_code == 200
    assert response.json()['items'][0]['text'] == 'Test comment'
