def test_register_user(client):
    response = client.post(
        "/auth/register",
        json={
            "username": "customer1",
            "password": "StockFlowTest123!"
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["username"] == "customer1"
    assert data["role"] == "customer"
    assert "id" in data
    assert "password" not in data
    assert "password_hash" not in data

def test_duplicate_registration(client):
    user = {
        "username": "customer1",
        "password": "StockFlowTest123!"
    }

    first_response = client.post(
        "/auth/register", json=user
    )

    second_response = client.post(
        "/auth/register", json=user
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 409

    assert second_response.json()["detail"] == (
        "Username already exists"
    )

def test_register_short_password(client):
    response = client.post(
        "/auth/register",
        json={
            "username": "customer1",
            "password": "short"
        }
    )

    assert response.status_code == 422


def test_register_admin_role(client):
    response = client.post(
        "/auth/register",
        json={
            "username": "customer1",
            "password": "StockFlowTest123!",
            "role": "admin"
        }
    )

    assert response.status_code == 422


def test_login_succeed(client, make_user):
    make_user()

    response = client.post(
        "/auth/login",
        data={
            "username": "customer1",
            "password": "StockFlowTest123!"
        }
    )


    assert response.status_code == 200

    data = response.json()

    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert len(data["access_token"]) > 0


def test_login_wrong_password(client, make_user):
    make_user()

    response = client.post(
        "/auth/login",
        data={
            "username": "customer1",
            "password": "WrongPassword123"
        }
    )

    assert response.status_code == 401

    assert response.json()["detail"] == (
        "Invalid username or password"
    )

def test_login_nonexistent_user(client):

    response = client.post(
        "/auth/login",
        data={
            "username": "nonexistent",
            "password": "StockFlowTest123!"
        }
    )

    assert response.status_code == 401

    assert response.json()["detail"] == (
        "Invalid username or password"
    )


def test_get_current_user(client, make_user):
    headers = make_user()

    response = client.get(
        "/auth/me",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["username"] == "customer1"
    assert response.json()["role"] == "customer"


def test_invalid_token(client):
    response = client.get(
        "/auth/me",
        headers={
            "Authorization": "Bearer invalid-token"
        }
    )

    assert response.status_code == 401

    assert response.json()["detail"] == (
        "Invalid or expired token"
    )

def test_admin_authentication(client, make_user):
    headers = make_user(
        username="admin1",
        role="admin"
    )

    response = client.get(
        "/auth/me",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["username"] == "admin1"
    assert response.json()["role"] == "admin"






