PROFILE = {
    "name": "Sharma Constructions",
    "business_type": "proprietorship",
    "turnovers": [{"year_start": 2024, "amount": "7000000"}],
}


def login_headers(client, email="owner@example.com"):
    client.post("/auth/register", json={"email": email, "password": "Practice123"})
    login = client.post("/auth/login", data={"username": email, "password": "Practice123"})
    return {"Authorization": f"Bearer {login.json()['access_token']}"}


def test_profile_needs_login(client):
    assert client.get("/profile").status_code == 401


def test_missing_profile_returns_404(client):
    assert client.get("/profile", headers=login_headers(client)).status_code == 404


def test_saved_profile_can_be_read(client):
    headers = login_headers(client)
    assert client.put("/profile", json=PROFILE, headers=headers).status_code == 200
    saved = client.get("/profile", headers=headers).json()
    assert saved["name"] == "Sharma Constructions"
    assert saved["turnovers"] == [{"year_start": 2024, "amount": "7000000.00"}]


def test_saving_again_replaces_old_values(client):
    headers = login_headers(client)
    client.put("/profile", json=PROFILE, headers=headers)
    changed = {**PROFILE, "turnovers": [{"year_start": 2024, "amount": "9000000"}]}
    saved = client.put("/profile", json=changed, headers=headers).json()
    assert saved["turnovers"] == [{"year_start": 2024, "amount": "9000000.00"}]


def test_users_cannot_see_each_others_profile(client):
    client.put("/profile", json=PROFILE, headers=login_headers(client))
    other = login_headers(client, "other@example.com")
    assert client.get("/profile", headers=other).status_code == 404


def test_same_year_twice_is_rejected(client):
    year = {"year_start": 2024, "amount": "7000000"}
    data = {**PROFILE, "turnovers": [year, year]}
    response = client.put("/profile", json=data, headers=login_headers(client))
    assert response.status_code == 422


def test_future_start_date_is_rejected(client):
    data = {**PROFILE, "started_on": "2099-01-01"}
    response = client.put("/profile", json=data, headers=login_headers(client))
    assert response.status_code == 422


def test_future_project_date_is_rejected(client):
    project = {"title": "School", "category": "civil", "value": "100", "completed_on": "2099-01-01"}
    data = {**PROFILE, "projects": [project]}
    response = client.put("/profile", json=data, headers=login_headers(client))
    assert response.status_code == 422


def test_certificate_can_be_valid_in_the_future(client):
    certificate = {"name": "ISO 9001", "valid_until": "2099-01-01"}
    data = {**PROFILE, "certifications": [certificate]}
    response = client.put("/profile", json=data, headers=login_headers(client))
    assert response.status_code == 200
