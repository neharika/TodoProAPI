
def test_create_todo_with_valid_token(client):
    # Register a user
    client.post(
        "/auth/register",
        json={
            "email": "todo_user@example.com",
            "password": "TestPass123",
        },
    )

    # Log in and obtain JWT
    login_response = client.post(
        "/auth/login",
        json={
            "email": "todo_user@example.com",
            "password": "TestPass123",
        },
    )

    token = login_response.json()["access_token"]

    # Use JWT to create a TODO
    response = client.post(
        "/todos/",
        json={
            "title": "Test automated TODO",
            "description": "Created using pytest",
        },
        headers={
            "Authorization": f"Bearer {token}"
        },
    )

    assert response.status_code == 201
    assert response.json()["title"] == "Test automated TODO"
    assert response.json()["completed"] is False


def test_create_todo_without_token(client):
    response = client.post(
        "/todos/",
        json={
            "title": "Unauthorized TODO",
            "description": "This should not be created",
        },
    )

    assert response.status_code == 401
    assert response.json()["detail"] == (
        "Invalid or expired authentication token"
    )


def test_create_todo_with_invalid_token(client):
    response = client.post(
        "/todos/",
        json={
            "title": "Invalid token TODO",
            "description": "This should not be created",
        },
        headers={
            "Authorization": "Bearer invalid.token.value"
        },
    )

    assert response.status_code == 401
    assert response.json()["detail"] == (
        "Invalid or expired authentication token"
    )


def test_list_todos(client):
    # Register and log in
    client.post(
        "/auth/register",
        json={
            "email": "listuser@example.com",
            "password": "TestPass123",
        },
    )

    login_response = client.post(
        "/auth/login",
        json={
            "email": "listuser@example.com",
            "password": "TestPass123",
        },
    )

    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Create two TODOs
    client.post(
        "/todos/",
        json={"title": "First task"},
        headers=headers,
    )

    client.post(
        "/todos/",
        json={"title": "Second task"},
        headers=headers,
    )

    # Retrieve TODO list
    response = client.get("/todos/", headers=headers)

    assert response.status_code == 200
    assert len(response.json()) == 2
    assert {todo["title"] for todo in response.json()} == {
        "First task",
        "Second task",
    }


def test_get_single_todo(client):
    client.post(
        "/auth/register",
        json={
            "email": "getuser@example.com",
            "password": "TestPass123",
        },
    )

    login_response = client.post(
        "/auth/login",
        json={
            "email": "getuser@example.com",
            "password": "TestPass123",
        },
    )

    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    create_response = client.post(
        "/todos/",
        json={"title": "Retrieve this task"},
        headers=headers,
    )

    todo_id = create_response.json()["id"]

    response = client.get(
        f"/todos/{todo_id}",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["id"] == todo_id
    assert response.json()["title"] == "Retrieve this task"

def test_update_todo(client):
    # Register a user
    client.post(
        "/auth/register",
        json={
            "email": "updateuser@example.com",
            "password": "TestPass123",
        },
    )

    # Log in and obtain JWT
    login_response = client.post(
        "/auth/login",
        json={
            "email": "updateuser@example.com",
            "password": "TestPass123",
        },
    )

    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Create a TODO
    create_response = client.post(
        "/todos/",
        json={"title": "Original task"},
        headers=headers,
    )

    todo_id = create_response.json()["id"]

    # Update the TODO
    response = client.patch(
        f"/todos/{todo_id}",
        json={"completed": True},
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["completed"] is True
    assert response.json()["title"] == "Original task"

def test_delete_todo(client):
    # Register a user
    client.post(
        "/auth/register",
        json={
            "email": "deleteuser@example.com",
            "password": "TestPass123",
        },
    )

    # Log in and obtain JWT
    login_response = client.post(
        "/auth/login",
        json={
            "email": "deleteuser@example.com",
            "password": "TestPass123",
        },
    )

    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Create a TODO
    create_response = client.post(
        "/todos/",
        json={"title": "Task to delete"},
        headers=headers,
    )

    todo_id = create_response.json()["id"]

    # Delete the TODO
    delete_response = client.delete(
        f"/todos/{todo_id}",
        headers=headers,
    )

    assert delete_response.status_code == 204

    # Confirm it no longer exists
    get_response = client.get(
        f"/todos/{todo_id}",
        headers=headers,
    )

    assert get_response.status_code == 404

def test_user_cannot_access_another_users_todo(client):
    # Register User A
    client.post(
        "/auth/register",
        json={
            "email": "usera@example.com",
            "password": "TestPass123",
        },
    )

    # Register User B
    client.post(
        "/auth/register",
        json={
            "email": "userb@example.com",
            "password": "TestPass123",
        },
    )

    # Log in User A
    login_a = client.post(
        "/auth/login",
        json={
            "email": "usera@example.com",
            "password": "TestPass123",
        },
    )

    headers_a = {
        "Authorization": f"Bearer {login_a.json()['access_token']}"
    }

    # Log in User B
    login_b = client.post(
        "/auth/login",
        json={
            "email": "userb@example.com",
            "password": "TestPass123",
        },
    )

    headers_b = {
        "Authorization": f"Bearer {login_b.json()['access_token']}"
    }

    # User A creates a TODO
    create_response = client.post(
        "/todos/",
        json={"title": "Private task belonging to User A"},
        headers=headers_a,
    )

    todo_id = create_response.json()["id"]

    # User B attempts to access User A's TODO
    response = client.get(
        f"/todos/{todo_id}",
        headers=headers_b,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "TODO not found"

def test_filter_todos_by_completion_status(client):
    # Register and log in
    client.post(
        "/auth/register",
        json={
            "email": "filteruser@example.com",
            "password": "TestPass123",
        },
    )

    login_response = client.post(
        "/auth/login",
        json={
            "email": "filteruser@example.com",
            "password": "TestPass123",
        },
    )

    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Create two TODOs
    first = client.post(
        "/todos/",
        json={"title": "Incomplete task"},
        headers=headers,
    )

    second = client.post(
        "/todos/",
        json={"title": "Completed task"},
        headers=headers,
    )

    # Mark the second TODO as completed
    todo_id = second.json()["id"]

    client.patch(
        f"/todos/{todo_id}",
        json={"completed": True},
        headers=headers,
    )

    # Filter completed TODOs
    completed_response = client.get(
        "/todos/?completed=true",
        headers=headers,
    )

    assert completed_response.status_code == 200
    assert len(completed_response.json()) == 1
    assert completed_response.json()[0]["title"] == "Completed task"

    # Filter incomplete TODOs
    incomplete_response = client.get(
        "/todos/?completed=false",
        headers=headers,
    )

    assert incomplete_response.status_code == 200
    assert len(incomplete_response.json()) == 1
    assert incomplete_response.json()[0]["title"] == "Incomplete task"

def test_paginate_todos(client):
    # Register and log in
    client.post(
        "/auth/register",
        json={
            "email": "paginationuser@example.com",
            "password": "TestPass123",
        },
    )

    login_response = client.post(
        "/auth/login",
        json={
            "email": "paginationuser@example.com",
            "password": "TestPass123",
        },
    )

    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Create three TODOs
    for title in ["Task A", "Task B", "Task C"]:
        client.post(
            "/todos/",
            json={"title": title},
            headers=headers,
        )

    # Retrieve only the first two results
    first_page = client.get(
        "/todos/?skip=0&limit=2&sort_by=title&sort_order=asc",
        headers=headers,
    )

    assert first_page.status_code == 200
    assert len(first_page.json()) == 2
    assert [todo["title"] for todo in first_page.json()] == [
        "Task A",
        "Task B",
    ]

    # Skip the first two results
    second_page = client.get(
        "/todos/?skip=2&limit=2&sort_by=title&sort_order=asc",
        headers=headers,
    )

    assert second_page.status_code == 200
    assert len(second_page.json()) == 1
    assert second_page.json()[0]["title"] == "Task C"

def test_sort_todos_by_title(client):
    # Register and log in
    client.post(
        "/auth/register",
        json={
            "email": "sortuser@example.com",
            "password": "TestPass123",
        },
    )

    login_response = client.post(
        "/auth/login",
        json={
            "email": "sortuser@example.com",
            "password": "TestPass123",
        },
    )

    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Create TODOs in deliberately unsorted order
    for title in ["Zebra task", "Apple task", "Mango task"]:
        client.post(
            "/todos/",
            json={"title": title},
            headers=headers,
        )

    # Test ascending order
    ascending = client.get(
        "/todos/?sort_by=title&sort_order=asc",
        headers=headers,
    )

    assert ascending.status_code == 200
    assert [todo["title"] for todo in ascending.json()] == [
        "Apple task",
        "Mango task",
        "Zebra task",
    ]

    # Test descending order
    descending = client.get(
        "/todos/?sort_by=title&sort_order=desc",
        headers=headers,
    )

    assert descending.status_code == 200
    assert [todo["title"] for todo in descending.json()] == [
        "Zebra task",
        "Mango task",
        "Apple task",
    ]

def test_update_nonexistent_todo(client):
    client.post(
        "/auth/register",
        json={
            "email": "missingupdate@example.com",
            "password": "TestPass123",
        },
    )

    login_response = client.post(
        "/auth/login",
        json={
            "email": "missingupdate@example.com",
            "password": "TestPass123",
        },
    )

    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    response = client.patch(
        "/todos/999",
        json={"completed": True},
        headers=headers,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "TODO not found"

def test_delete_nonexistent_todo(client):
    client.post(
        "/auth/register",
        json={
            "email": "missingdelete@example.com",
            "password": "TestPass123",
        },
    )

    login_response = client.post(
        "/auth/login",
        json={
            "email": "missingdelete@example.com",
            "password": "TestPass123",
        },
    )

    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    response = client.delete(
        "/todos/999",
        headers=headers,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "TODO not found"

def test_create_todo_with_empty_title(client):
    client.post(
        "/auth/register",
        json={
            "email": "emptytitle@example.com",
            "password": "TestPass123",
        },
    )

    login_response = client.post(
        "/auth/login",
        json={
            "email": "emptytitle@example.com",
            "password": "TestPass123",
        },
    )

    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post(
        "/todos/",
        json={"title": ""},
        headers=headers,
    )

    assert response.status_code == 422

def test_invalid_pagination_values(client):
    client.post(
        "/auth/register",
        json={
            "email": "paginationvalidation@example.com",
            "password": "TestPass123",
        },
    )

    login_response = client.post(
        "/auth/login",
        json={
            "email": "paginationvalidation@example.com",
            "password": "TestPass123",
        },
    )

    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Negative skip is invalid
    response_skip = client.get(
        "/todos/?skip=-1",
        headers=headers,
    )

    assert response_skip.status_code == 422

    # Zero limit is invalid
    response_limit = client.get(
        "/todos/?limit=0",
        headers=headers,
    )

    assert response_limit.status_code == 422

    # Limit above 100 is invalid
    response_large_limit = client.get(
        "/todos/?limit=101",
        headers=headers,
    )

    assert response_large_limit.status_code == 422

def test_user_cannot_update_or_delete_another_users_todo(client):
    # Register two users
    for email in ["owner@example.com", "other@example.com"]:
        client.post(
            "/auth/register",
            json={
                "email": email,
                "password": "TestPass123",
            },
        )

    # Log in both users
    owner_login = client.post(
        "/auth/login",
        json={
            "email": "owner@example.com",
            "password": "TestPass123",
        },
    )

    other_login = client.post(
        "/auth/login",
        json={
            "email": "other@example.com",
            "password": "TestPass123",
        },
    )

    owner_headers = {
        "Authorization": f"Bearer {owner_login.json()['access_token']}"
    }

    other_headers = {
        "Authorization": f"Bearer {other_login.json()['access_token']}"
    }

    # Owner creates a TODO
    create_response = client.post(
        "/todos/",
        json={"title": "Owner's private task"},
        headers=owner_headers,
    )

    todo_id = create_response.json()["id"]

    # Other user attempts to update it
    update_response = client.patch(
        f"/todos/{todo_id}",
        json={"title": "Hacked task"},
        headers=other_headers,
    )

    assert update_response.status_code == 404

    # Other user attempts to delete it
    delete_response = client.delete(
        f"/todos/{todo_id}",
        headers=other_headers,
    )

    assert delete_response.status_code == 404

    # Confirm the owner's original TODO still exists
    verify_response = client.get(
        f"/todos/{todo_id}",
        headers=owner_headers,
    )

    assert verify_response.status_code == 200
    assert verify_response.json()["title"] == "Owner's private task"


def test_get_nonexistent_todo(client):
    client.post(
        "/auth/register",
        json={
            "email": "missingget@example.com",
            "password": "TestPass123",
        },
    )

    login_response = client.post(
        "/auth/login",
        json={
            "email": "missingget@example.com",
            "password": "TestPass123",
        },
    )

    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get(
        "/todos/999",
        headers=headers,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "TODO not found"
