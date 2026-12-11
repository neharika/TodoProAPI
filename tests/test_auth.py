
from todo_api.auth import create_access_token


def test_register_user(client):
    response = client.post(
        "/auth/register",
        json={
            "email": "newuser@example.com",
            "password": "TestPass123",
        },
    )

    assert response.status_code == 201
    assert response.json()["email"] == "newuser@example.com"
    assert "password" not in response.json()
    assert "password_hash" not in response.json()



def test_register_duplicate_email(client):
    user_data = {
        "email": "duplicate@example.com",
        "password": "TestPass123",
    }

    first_response = client.post(
        "/auth/register",
        json=user_data,
    )

    second_response = client.post(
        "/auth/register",
        json=user_data,
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 409
    assert second_response.json()["detail"] == "Email already registered"



def test_login_success(client):
    # First, register a user
    client.post(
        "/auth/register",
        json={
            "email": "loginuser@example.com",
            "password": "TestPass123",
        },
    )

    # Then, log in with the same credentials
    response = client.post(
        "/auth/login",
        json={
            "email": "loginuser@example.com",
            "password": "TestPass123",
        },
    )

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"


def test_login_wrong_password(client):
    # Register a user
    client.post(
        "/auth/register",
        json={
            "email": "wrongpass@example.com",
            "password": "TestPass123",
        },
    )

    # Attempt login with an incorrect password
    response = client.post(
        "/auth/login",
        json={
            "email": "wrongpass@example.com",
            "password": "WrongPass123",
        },
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"


def test_login_unknown_email(client):
    response = client.post(
        "/auth/login",
        json={
            "email": "unknown@example.com",
            "password": "TestPass123",
        },
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"


def test_register_invalid_email(client):
    response = client.post(
        "/auth/register",
        json={
            "email": "not-an-email",
            "password": "TestPass123",
        },
    )

    assert response.status_code == 422

def test_register_short_password(client):
    response = client.post(
        "/auth/register",
        json={
            "email": "shortpass@example.com",
            "password": "12345",
        },
    )

    assert response.status_code == 422


def test_protected_endpoint_rejects_valid_token_without_subject(client):
    token = create_access_token({})

    response = client.get(
        "/todos/",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid or expired authentication token"


def test_protected_endpoint_rejects_token_for_nonexistent_user(client):
    token = create_access_token({"sub": "999999"})

    response = client.get(
        "/todos/",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid or expired authentication token"
