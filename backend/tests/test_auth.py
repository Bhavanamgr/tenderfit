from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta

from fastapi.testclient import TestClient

from app.core.rate_limit import LoginLimiter
from app.core.security import create_access_token, decode_access_token
from app.main import app
from app.services import auth as auth_service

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


def test_email_with_spaces_and_capitals_can_log_in(client):
    client.post("/auth/register", json=USER)
    response = client.post("/auth/login", data={**LOGIN, "username": "  Owner@Example.COM "})
    assert response.status_code == 200


def test_blocked_attacker_does_not_lock_out_the_owner(client):
    client.post("/auth/register", json=USER)
    attacker = TestClient(app, client=("203.0.113.9", 5000))
    wrong = {**LOGIN, "password": "wrong-password"}
    for _ in range(5):
        attacker.post("/auth/login", data=wrong)
    assert attacker.post("/auth/login", data=LOGIN).status_code == 429
    # the owner, from another address, can still log in
    assert client.post("/auth/login", data=LOGIN).status_code == 200


def test_one_address_cannot_try_many_emails(client):
    for number in range(20):
        email = f"guess{number}@example.com"
        assert client.post("/auth/login", data={"username": email, "password": "x"}).status_code == 401
    response = client.post("/auth/login", data={"username": "another@example.com", "password": "x"})
    assert response.status_code == 429


def test_successful_logins_do_not_use_up_the_address_limit(client):
    client.post("/auth/register", json=USER)
    for _ in range(25):
        assert client.post("/auth/login", data=LOGIN).status_code == 200


def test_parallel_requests_cannot_get_past_the_limit():
    limiter = LoginLimiter(max_failures=5)
    with ThreadPoolExecutor(max_workers=20) as pool:
        allowed = list(pool.map(lambda _: limiter.start_attempt("key"), range(50)))
    assert allowed.count(True) == 5


def test_unknown_email_still_checks_a_password(client, monkeypatch):
    checked = []
    real_verify = auth_service.verify_password

    def counting_verify(password, password_hash):
        checked.append(password_hash)
        return real_verify(password, password_hash)

    monkeypatch.setattr(auth_service, "verify_password", counting_verify)
    client.post("/auth/login", data={"username": "nobody@example.com", "password": "x"})
    assert checked == [auth_service.DUMMY_PASSWORD_HASH]


def test_api_sends_security_headers(client):
    headers = client.get("/health").headers
    assert headers["X-Content-Type-Options"] == "nosniff"
    assert headers["X-Frame-Options"] == "DENY"
    assert headers["Cache-Control"] == "no-store"


def test_refresh_gives_a_new_token_with_the_same_login_time(client):
    client.post("/auth/register", json=USER)
    token = client.post("/auth/login", data=LOGIN).json()["access_token"]
    response = client.post("/auth/refresh", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    new_token = response.json()["access_token"]
    assert client.get("/auth/me", headers={"Authorization": f"Bearer {new_token}"}).status_code == 200
    old, new = decode_access_token(token), decode_access_token(new_token)
    assert new["auth_time"] == old["auth_time"]
    assert new["exp"] >= old["exp"]


def test_refresh_stops_after_the_session_limit(client):
    user_id = client.post("/auth/register", json=USER).json()["id"]
    nine_hours_ago = datetime.now(UTC) - timedelta(hours=9)
    token = create_access_token(user_id, logged_in_at=nine_hours_ago)
    response = client.post("/auth/refresh", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 401
    assert response.json()["detail"] == "Your session has ended. Please log in again."


def test_refresh_needs_a_valid_token(client):
    assert client.post("/auth/refresh").status_code == 401
    assert client.post("/auth/refresh", headers={"Authorization": "Bearer nonsense"}).status_code == 401
