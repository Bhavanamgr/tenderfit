USER = {"email": "owner@example.com", "password": "Practice123"}
LOGIN = {"username": "owner@example.com", "password": "Practice123"}


def test_register_does_not_return_password(client):
    response = client.post("/auth/register", json=USER)
    assert response.status_code == 201
    assert set(response.json()) == {"id", "email", "created_at"}


def test_same_email_cannot_register_twice(client):
    client.post("/auth/register", json=USER)
    response = client.post("/auth/register", json=USER)
    assert response.status_code == 409


def test_wrong_password_is_rejected(client):
    client.post("/auth/register", json=USER)
    response = client.post("/auth/login", data={**LOGIN, "password": "wrong-password"})
    assert response.status_code == 401


def test_me_needs_a_token(client):
    assert client.get("/auth/me").status_code == 401


def test_me_returns_logged_in_user(client):
    client.post("/auth/register", json=USER)
    token = client.post("/auth/login", data=LOGIN).json()["access_token"]
    response = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert response.json()["email"] == USER["email"]
