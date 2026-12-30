from datetime import date

import pytest

from app.ai.schemas import RequirementDraft

from test_analysis import prepared_tender
from test_requirements import REAL_QUOTE
from test_tenders import login_headers

# A verified requirement that code cannot check, so its result is UNCLEAR.
NOT_BLACKLISTED = RequirementDraft(
    category="other",
    description="The bidder must not be blacklisted",
    is_mandatory=True,
    page_number=1,
    source_quote="Minimum annual turnover",
)


@pytest.fixture(autouse=True)
def fixed_setup(monkeypatch, tmp_path):
    monkeypatch.setattr("app.services.tender.UPLOAD_DIR", tmp_path)
    monkeypatch.setattr("app.services.analysis.today", lambda: date(2026, 12, 26))


def analysed_tender(client, monkeypatch):
    headers, tender_id = prepared_tender(client, monkeypatch, REAL_QUOTE, NOT_BLACKLISTED)
    analysis = client.post(f"/tenders/{tender_id}/analyses", headers=headers).json()
    return headers, tender_id, analysis


def confirm_url(tender_id, analysis, result):
    return f"/tenders/{tender_id}/analyses/{analysis['id']}/results/{result['id']}/confirmation"


def test_confirming_the_unclear_rule_makes_result_eligible(client, monkeypatch):
    headers, tender_id, analysis = analysed_tender(client, monkeypatch)
    assert analysis["overall_result"] == "UNCLEAR"

    unclear = analysis["results"][1]
    response = client.put(confirm_url(tender_id, analysis, unclear), json={"confirmed": True}, headers=headers)
    assert response.status_code == 200
    assert response.json()["overall_result"] == "ELIGIBLE"
    assert response.json()["results"][1]["user_confirmed"] is True


def test_removing_confirmation_makes_result_unclear_again(client, monkeypatch):
    headers, tender_id, analysis = analysed_tender(client, monkeypatch)
    url = confirm_url(tender_id, analysis, analysis["results"][1])
    client.put(url, json={"confirmed": True}, headers=headers)
    response = client.put(url, json={"confirmed": False}, headers=headers)
    assert response.json()["overall_result"] == "UNCLEAR"


def test_only_unclear_results_can_be_confirmed(client, monkeypatch):
    headers, tender_id, analysis = analysed_tender(client, monkeypatch)
    eligible = analysis["results"][0]
    response = client.put(confirm_url(tender_id, analysis, eligible), json={"confirmed": True}, headers=headers)
    assert response.status_code == 400


def test_wrong_result_id_returns_404(client, monkeypatch):
    headers, tender_id, analysis = analysed_tender(client, monkeypatch)
    url = f"/tenders/{tender_id}/analyses/{analysis['id']}/results/99999/confirmation"
    assert client.put(url, json={"confirmed": True}, headers=headers).status_code == 404


def test_users_cannot_confirm_others_results(client, monkeypatch):
    _, tender_id, analysis = analysed_tender(client, monkeypatch)
    other = login_headers(client, "other@example.com")
    url = confirm_url(tender_id, analysis, analysis["results"][1])
    assert client.put(url, json={"confirmed": True}, headers=other).status_code == 404
