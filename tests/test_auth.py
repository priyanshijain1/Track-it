def test_register_user(client):
    response = client.post(
        "/auth/register",
        json={
            "name": "Priya",
            "email": "priya@example.com",
            "password": "password123",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Priya"
    assert data["email"] == "priya@example.com"

    assert "password" not in data
    assert "password_hash" not in data


def test_register_duplicate_email(client):
    user_data = {
        "name": "Priya",
        "email": "priya@example.com",
        "password": "password123",
    }

    first_response = client.post("/auth/register", json=user_data)
    second_response = client.post("/auth/register", json=user_data)

    assert first_response.status_code == 201
    assert second_response.status_code == 409


def test_register_invalid_email(client):
    response = client.post(
        "/auth/register",
        json={
            "name": "Priya",
            "email": "not-an-email",
            "password": "password123",
        },
    )
    assert response.status_code == 422


def test_register_short_password(client):
    response = client.post(
        "/auth/register",
        json={
            "name": "Priya",
            "email": "priya@example.com",
            "password": "123",
        },
    )

    assert response.status_code == 422


def test_login_success(client, registered_user):
    response = client.post(
        "/auth/token",
        data={
            "username": "test@example.com",
            "password": "testpassword123",
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_wrong_password(client, registered_user):
    response = client.post(
        "/auth/token",
        data={
            "username": "test@example.com",
            "password": "wrongpassword",
        },
    )

    assert response.status_code == 401


def test_login_unknown_user(client):
    response = client.post(
        "/auth/token",
        data={
            "username": "unknown@example.com",
            "password": "password123",
        },
    )

    assert response.status_code == 401


def test_protected_endpoint_without_token(client):
    response = client.get("/auth/me")
    assert response.status_code == 401


def test_protected_endpoint_with_invalid_token(client):
    response = client.get(
        "/auth/me",
        headers={"Authorization": "Bearer invalid-token"},
    )
    assert response.status_code == 401


def test_get_current_user(client, auth_headers):
    response = client.get(
        "/auth/me",
        headers=auth_headers,
    )
    assert response.status_code == 200
    assert response.json()["email"] == "test@example.com"
