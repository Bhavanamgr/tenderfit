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


def test_too_many_wrong_passwords_are_blocked(client):
    client.post("/auth/register", json=USER)
    wrong = {**LOGIN, "password": "wrong-password"}
    for _ in range(5):
        assert client.post("/auth/login", data=wrong).status_code == 401
    assert client.post("/auth/login", data=wrong).status_code == 429
    # even the right password waits until the block ends
    assert client.post("/auth/login", data=LOGIN).status_code == 429


def test_successful_login_resets_the_counter(client):
    client.post("/auth/register", json=USER)
    wrong = {**LOGIN, "password": "wrong-password"}
    for _ in range(4):
        client.post("/auth/login", data=wrong)
    assert client.post("/auth/login", data=LOGIN).status_code == 200
    for _ in range(4):
        assert client.post("/auth/login", data=wrong).status_code == 401
