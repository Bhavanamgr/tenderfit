import pytest

from app.ai.extraction import ExtractionError
from app.ai.schemas import ExtractionResult, RequirementDraft

from test_tenders import login_headers, make_pdf, upload

TENDER_PDF = make_pdf("Minimum annual turnover Rs 50 lakh")

REAL_QUOTE = RequirementDraft(
    category="turnover",
    description="Turnover of at least Rs 50 lakh",
    is_mandatory=True,
    page_number=1,
    source_quote="Minimum annual turnover Rs 50 lakh",
    amount_rupees=5000000,
)
INVENTED_QUOTE = RequirementDraft(
    category="experience",
    description="Five years of experience",
    is_mandatory=True,
    page_number=1,
    source_quote="Bidder must have 5 years of experience",
    years=5,
)


@pytest.fixture(autouse=True)
def temporary_upload_folder(monkeypatch, tmp_path):
    monkeypatch.setattr("app.services.tender.UPLOAD_DIR", tmp_path)


@pytest.fixture
def fake_gemini(monkeypatch):
    def answer(tender_text):
        assert '<page number="1">' in tender_text
        return ExtractionResult(requirements=[REAL_QUOTE, INVENTED_QUOTE])

    monkeypatch.setattr("app.ai.extraction.ask_gemini", answer)


def uploaded_tender(client):
    headers = login_headers(client)
    tender_id = upload(client, headers, content=TENDER_PDF).json()["id"]
    return headers, tender_id


def test_extraction_saves_requirements(client, fake_gemini):
    headers, tender_id = uploaded_tender(client)
    response = client.post(f"/tenders/{tender_id}/extract", headers=headers)
    assert response.status_code == 200

    saved = client.get(f"/tenders/{tender_id}/requirements", headers=headers).json()
    assert [r["category"] for r in saved] == ["turnover", "experience"]
    assert saved[0]["amount_rupees"] == "5000000.00"


def test_invented_quote_is_flagged_for_review(client, fake_gemini):
    headers, tender_id = uploaded_tender(client)
    saved = client.post(f"/tenders/{tender_id}/extract", headers=headers).json()
    assert saved[0]["quote_verified"] is True
    assert saved[0]["review_status"] == "pending"
    assert saved[1]["quote_verified"] is False
    assert saved[1]["review_status"] == "needs_review"


def test_running_again_replaces_old_results(client, fake_gemini):
    headers, tender_id = uploaded_tender(client)
    client.post(f"/tenders/{tender_id}/extract", headers=headers)
    client.post(f"/tenders/{tender_id}/extract", headers=headers)
    saved = client.get(f"/tenders/{tender_id}/requirements", headers=headers).json()
    assert len(saved) == 2


def test_ai_failure_returns_502(client, monkeypatch):
    def broken(tender_text):
        raise ExtractionError("The AI could not read this tender. Please try again.")

    monkeypatch.setattr("app.ai.extraction.ask_gemini", broken)
    headers, tender_id = uploaded_tender(client)
    response = client.post(f"/tenders/{tender_id}/extract", headers=headers)
    assert response.status_code == 502


def test_users_cannot_extract_others_tenders(client, fake_gemini):
    _, tender_id = uploaded_tender(client)
    other = login_headers(client, "other@example.com")
    assert client.post(f"/tenders/{tender_id}/extract", headers=other).status_code == 404
