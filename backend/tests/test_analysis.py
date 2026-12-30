from datetime import date

import pytest

from app.ai.schemas import ExtractionResult

from test_requirements import INVENTED_QUOTE, REAL_QUOTE, TENDER_PDF
from test_tenders import login_headers, upload

PROFILE = {
    "name": "Sharma Constructions",
    "business_type": "proprietorship",
    "started_on": "2020-04-01",
    "turnovers": [
        {"year_start": 2025, "amount": "7000000"},
        {"year_start": 2024, "amount": "6000000"},
        {"year_start": 2023, "amount": "5000000"},
    ],
}


@pytest.fixture(autouse=True)
def fixed_setup(monkeypatch, tmp_path):
    monkeypatch.setattr("app.services.tender.UPLOAD_DIR", tmp_path)
    monkeypatch.setattr("app.services.analysis.today", lambda: date(2026, 12, 26))


def prepared_tender(client, monkeypatch, *requirements, with_profile=True):
    headers = login_headers(client)
    if with_profile:
        client.put("/profile", json=PROFILE, headers=headers)
    tender_id = upload(client, headers, content=TENDER_PDF).json()["id"]
    if requirements:
        fake = ExtractionResult(requirements=list(requirements))
        monkeypatch.setattr("app.ai.extraction.ask_gemini", lambda text: fake)
        client.post(f"/tenders/{tender_id}/extract", headers=headers)
    return headers, tender_id


def test_eligible_when_every_rule_passes(client, monkeypatch):
    headers, tender_id = prepared_tender(client, monkeypatch, REAL_QUOTE)
    response = client.post(f"/tenders/{tender_id}/analyses", headers=headers)
    assert response.status_code == 201
    analysis = response.json()
    assert analysis["overall_result"] == "ELIGIBLE"
    assert "Rs 60 lakh" in analysis["results"][0]["explanation"]


def test_unverified_requirement_makes_result_unclear(client, monkeypatch):
    headers, tender_id = prepared_tender(client, monkeypatch, REAL_QUOTE, INVENTED_QUOTE)
    analysis = client.post(f"/tenders/{tender_id}/analyses", headers=headers).json()
    assert analysis["overall_result"] == "UNCLEAR"


def test_profile_is_needed_first(client, monkeypatch):
    headers, tender_id = prepared_tender(client, monkeypatch, REAL_QUOTE, with_profile=False)
    response = client.post(f"/tenders/{tender_id}/analyses", headers=headers)
    assert response.status_code == 400


def test_ai_extraction_is_needed_first(client, monkeypatch):
    headers, tender_id = prepared_tender(client, monkeypatch)
    response = client.post(f"/tenders/{tender_id}/analyses", headers=headers)
    assert response.status_code == 400


def test_history_shows_latest_first(client, monkeypatch):
    headers, tender_id = prepared_tender(client, monkeypatch, REAL_QUOTE)
    first = client.post(f"/tenders/{tender_id}/analyses", headers=headers).json()["id"]
    second = client.post(f"/tenders/{tender_id}/analyses", headers=headers).json()["id"]
    history = client.get(f"/tenders/{tender_id}/analyses", headers=headers).json()
    assert [a["id"] for a in history] == [second, first]


def test_users_cannot_analyse_others_tenders(client, monkeypatch):
    _, tender_id = prepared_tender(client, monkeypatch, REAL_QUOTE)
    other = login_headers(client, "other@example.com")
    assert client.post(f"/tenders/{tender_id}/analyses", headers=other).status_code == 404


def latest_analysis(client, headers, tender_id):
    return client.get(f"/tenders/{tender_id}/analyses", headers=headers).json()[0]


def find_requirements_again(client, monkeypatch, headers, tender_id, *requirements):
    fake = ExtractionResult(requirements=list(requirements))
    monkeypatch.setattr("app.ai.extraction.ask_gemini", lambda text: fake)
    client.post(f"/tenders/{tender_id}/extract", headers=headers)


def test_new_check_is_up_to_date(client, monkeypatch):
    headers, tender_id = prepared_tender(client, monkeypatch, REAL_QUOTE)
    analysis = client.post(f"/tenders/{tender_id}/analyses", headers=headers).json()
    assert analysis["profile_changed"] is False
    assert analysis["requirements_changed"] is False


def test_changing_the_profile_marks_the_check_out_of_date(client, monkeypatch):
    headers, tender_id = prepared_tender(client, monkeypatch, REAL_QUOTE)
    client.post(f"/tenders/{tender_id}/analyses", headers=headers)
    client.put("/profile", json={**PROFILE, "name": "Sharma Builders"}, headers=headers)
    analysis = latest_analysis(client, headers, tender_id)
    assert analysis["profile_changed"] is True
    assert analysis["requirements_changed"] is False


def test_saving_the_same_profile_in_another_order_is_not_a_change(client, monkeypatch):
    headers, tender_id = prepared_tender(client, monkeypatch, REAL_QUOTE)
    client.post(f"/tenders/{tender_id}/analyses", headers=headers)
    reordered = {**PROFILE, "turnovers": list(reversed(PROFILE["turnovers"]))}
    client.put("/profile", json=reordered, headers=headers)
    assert latest_analysis(client, headers, tender_id)["profile_changed"] is False


def test_different_requirements_mark_the_check_out_of_date(client, monkeypatch):
    headers, tender_id = prepared_tender(client, monkeypatch, REAL_QUOTE)
    client.post(f"/tenders/{tender_id}/analyses", headers=headers)
    find_requirements_again(client, monkeypatch, headers, tender_id, REAL_QUOTE, INVENTED_QUOTE)
    assert latest_analysis(client, headers, tender_id)["requirements_changed"] is True


def test_finding_the_same_requirements_again_is_not_a_change(client, monkeypatch):
    headers, tender_id = prepared_tender(client, monkeypatch, REAL_QUOTE)
    client.post(f"/tenders/{tender_id}/analyses", headers=headers)
    find_requirements_again(client, monkeypatch, headers, tender_id, REAL_QUOTE)
    assert latest_analysis(client, headers, tender_id)["requirements_changed"] is False


def test_checking_again_clears_the_warning(client, monkeypatch):
    headers, tender_id = prepared_tender(client, monkeypatch, REAL_QUOTE)
    client.post(f"/tenders/{tender_id}/analyses", headers=headers)
    client.put("/profile", json={**PROFILE, "name": "Sharma Builders"}, headers=headers)
    analysis = client.post(f"/tenders/{tender_id}/analyses", headers=headers).json()
    assert analysis["profile_changed"] is False
