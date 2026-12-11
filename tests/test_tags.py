from sqlalchemy import delete, func, select

from todo_api.models import Todo, todo_tags


def auth_headers(client, email):
    client.post("/auth/register", json={"email": email, "password": "TestPass123"})
    login = client.post("/auth/login", json={"email": email, "password": "TestPass123"})
    return {"Authorization": f"Bearer {login.json()['access_token']}"}


def test_tag_crud_assignments_and_counts(client):
    headers = auth_headers(client, "tags@example.com")
    todo = client.post("/todos/", json={"title": "Release"}, headers=headers).json()
    work = client.post("/tags/", json={"name": " Work "}, headers=headers)
    urgent = client.post("/tags/", json={"name": "urgent"}, headers=headers)
    assert work.status_code == urgent.status_code == 201
    work_id, urgent_id = work.json()["id"], urgent.json()["id"]

    assigned = client.put(f"/todos/{todo['id']}/tags/{work_id}", headers=headers)
    assert assigned.status_code == 200
    assert assigned.json()["tags"] == [{"id": work_id, "name": "Work"}]
    # Repeated assignment is safe and doesn't duplicate the tag.
    client.put(f"/todos/{todo['id']}/tags/{work_id}", headers=headers)
    client.put(f"/todos/{todo['id']}/tags/{urgent_id}", headers=headers)

    filtered = client.get("/todos/?tag=WORK&tag=urgent", headers=headers)
    assert [item["id"] for item in filtered.json()] == [todo["id"]]
    assert client.get("/todos/?tag=unknown", headers=headers).json() == []
    listed = client.get("/tags/", headers=headers).json()
    assert {item["name"]: item["todo_count"] for item in listed} == {"Work": 1, "urgent": 1}

    removed = client.delete(f"/todos/{todo['id']}/tags/{work_id}", headers=headers)
    assert removed.status_code == 204
    assert client.delete(f"/todos/{todo['id']}/tags/{work_id}", headers=headers).status_code == 204
    assert client.get(f"/todos/{todo['id']}", headers=headers).json()["tags"] == [
        {"id": urgent_id, "name": "urgent"}
    ]


def test_tag_validation_conflicts_and_rename(client):
    headers = auth_headers(client, "tag-validation@example.com")
    assert client.post("/tags/", json={"name": "  "}, headers=headers).status_code == 422
    created = client.post("/tags/", json={"name": "Work"}, headers=headers)
    assert created.status_code == 201
    assert client.post("/tags/", json={"name": " work "}, headers=headers).status_code == 409
    renamed = client.patch(f"/tags/{created.json()['id']}", json={"name": "Home"}, headers=headers)
    assert renamed.status_code == 200
    assert renamed.json()["name"] == "Home"


def test_tag_rename_conflict_rolls_back_original_name(client):
    headers = auth_headers(client, "tag-rename-conflict@example.com")
    first = client.post("/tags/", json={"name": "Work"}, headers=headers).json()
    second = client.post("/tags/", json={"name": "Urgent"}, headers=headers).json()

    conflict = client.patch(
        f"/tags/{first['id']}",
        json={"name": " urgent "},
        headers=headers,
    )

    assert conflict.status_code == 409
    tags = {tag["id"]: tag["name"] for tag in client.get("/tags/", headers=headers).json()}
    assert tags == {first["id"]: "Work", second["id"]: "Urgent"}


def test_tags_and_assignments_are_isolated_by_user(client):
    owner = auth_headers(client, "tag-owner@example.com")
    other = auth_headers(client, "tag-other@example.com")
    todo = client.post("/todos/", json={"title": "Private"}, headers=owner).json()
    tag = client.post("/tags/", json={"name": "private"}, headers=owner).json()

    assert client.get("/tags/", headers=other).json() == []
    assert client.patch(
        f"/tags/{tag['id']}", json={"name": "stolen"}, headers=other
    ).status_code == 404
    assert client.put(f"/todos/{todo['id']}/tags/{tag['id']}", headers=other).status_code == 404
    assert client.put(f"/todos/{todo['id']}/tags/{tag['id']}", headers=owner).status_code == 200
    assert client.get("/todos/?tag=private", headers=other).json() == []


def test_delete_tag_clears_assignments_and_checks_auth(client):
    headers = auth_headers(client, "tag-delete@example.com")
    todo = client.post("/todos/", json={"title": "Keep task"}, headers=headers).json()
    tag = client.post("/tags/", json={"name": "remove"}, headers=headers).json()
    client.put(f"/todos/{todo['id']}/tags/{tag['id']}", headers=headers)
    assert client.delete(f"/tags/{tag['id']}", headers=headers).status_code == 204
    assert client.get(f"/todos/{todo['id']}", headers=headers).json()["tags"] == []
    assert client.delete("/tags/999", headers=headers).status_code == 404
    assert client.post("/tags/", json={"name": "no auth"}).status_code == 401


def test_assignment_and_removal_return_404_for_missing_resources(client):
    headers = auth_headers(client, "tag-missing-resources@example.com")
    todo = client.post("/todos/", json={"title": "Owned task"}, headers=headers).json()
    tag = client.post("/tags/", json={"name": "owned"}, headers=headers).json()

    assign_missing_tag = client.put(
        f"/todos/{todo['id']}/tags/999999",
        headers=headers,
    )
    remove_from_missing_todo = client.delete(
        f"/todos/999999/tags/{tag['id']}",
        headers=headers,
    )
    remove_missing_tag = client.delete(
        f"/todos/{todo['id']}/tags/999999",
        headers=headers,
    )

    assert assign_missing_tag.status_code == 404
    assert remove_from_missing_todo.status_code == 404
    assert remove_missing_tag.status_code == 404


def test_sqlite_foreign_keys_are_enabled(sqlite_engine):
    with sqlite_engine.connect() as connection:
        enabled = connection.exec_driver_sql("PRAGMA foreign_keys").scalar_one()

    assert enabled == 1


def test_deleting_todo_removes_tag_association_rows(client, sqlite_engine):
    headers = auth_headers(client, "todo-association-cascade@example.com")
    todo = client.post("/todos/", json={"title": "Delete me"}, headers=headers).json()
    tag = client.post("/tags/", json={"name": "cascade"}, headers=headers).json()
    assigned = client.put(
        f"/todos/{todo['id']}/tags/{tag['id']}",
        headers=headers,
    )
    assert assigned.status_code == 200

    with sqlite_engine.connect() as connection:
        before_delete = connection.execute(
            select(func.count()).select_from(todo_tags)
        ).scalar_one()
    assert before_delete == 1

    # Use SQL directly to verify the database's ON DELETE CASCADE behavior.
    with sqlite_engine.begin() as connection:
        connection.execute(delete(Todo).where(Todo.id == todo["id"]))

    with sqlite_engine.connect() as connection:
        remaining = connection.execute(
            select(func.count()).select_from(todo_tags)
        ).scalar_one()
    assert remaining == 0
