from datetime import date

import pytest

from test_analysis import prepared_tender
from test_requirements import INVENTED_QUOTE, REAL_QUOTE
from test_tenders import login_headers, make_pdf, upload


@pytest.fixture(autouse=True)
def fixed_setup(monkeypatch, tmp_path):
    monkeypatch.setattr("app.services.tender.UPLOAD_DIR", tmp_path)
    monkeypatch.setattr("app.services.analysis.today", lambda: date(2026, 12, 26))


def test_new_user_sees_zeros(client):
    dashboard = client.get("/dashboard", headers=login_headers(client)).json()
    assert dashboard == {
        "total_tenders": 0,
        "checked_tenders": 0,
        "eligible": 0,
        "not_eligible": 0,
        "unclear": 0,
        "recent": [],
    }


def test_counts_use_latest_check_of_each_tender(client, monkeypatch):
    headers, tender_id = prepared_tender(client, monkeypatch, REAL_QUOTE)
    client.post(f"/tenders/{tender_id}/analyses", headers=headers)
    client.post(f"/tenders/{tender_id}/analyses", headers=headers)
    upload(client, headers, content=make_pdf("A second tender that is not checked yet"))

    dashboard = client.get("/dashboard", headers=headers).json()
    assert dashboard["total_tenders"] == 2
    assert dashboard["checked_tenders"] == 1
    assert dashboard["eligible"] == 1
    assert len(dashboard["recent"]) == 1
    assert dashboard["recent"][0]["tender_id"] == tender_id


def test_unclear_result_is_counted(client, monkeypatch):
    headers, tender_id = prepared_tender(client, monkeypatch, REAL_QUOTE, INVENTED_QUOTE)
    client.post(f"/tenders/{tender_id}/analyses", headers=headers)
    dashboard = client.get("/dashboard", headers=headers).json()
    assert dashboard["unclear"] == 1
    assert dashboard["recent"][0]["overall_result"] == "UNCLEAR"


def test_other_users_tenders_are_not_counted(client, monkeypatch):
    headers, tender_id = prepared_tender(client, monkeypatch, REAL_QUOTE)
    client.post(f"/tenders/{tender_id}/analyses", headers=headers)
    other = login_headers(client, "other@example.com")
    assert client.get("/dashboard", headers=other).json()["total_tenders"] == 0


def test_dashboard_needs_login(client):
    assert client.get("/dashboard").status_code == 401
