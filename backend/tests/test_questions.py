from types import SimpleNamespace

import httpx
import pytest

from app.ai import embeddings
from app.ai.answering import AnswerDraft
from app.ai.embeddings import EmbeddingError

from test_requirements import TENDER_PDF
from test_tenders import login_headers, upload

KEYWORDS = ["turnover", "experience", "emd"]
REAL_EMBED_TEXTS = embeddings.embed_texts  # saved before the fixture replaces it


def fake_embed(texts):
    # one slot per keyword, so similar texts get similar vectors
    vectors = []
    for text in texts:
        vector = [0.0] * 768
        for position, keyword in enumerate(KEYWORDS):
            if keyword in text.lower():
                vector[position] = 1.0
        vector[-1] = 0.1
        vectors.append(vector)
    return vectors


@pytest.fixture(autouse=True)
def fake_ai(monkeypatch, tmp_path):
    monkeypatch.setattr("app.services.tender.UPLOAD_DIR", tmp_path)
    calls = []

    def counting_embed(texts):
        calls.append(len(texts))
        return fake_embed(texts)

    monkeypatch.setattr("app.ai.embeddings.embed_texts", counting_embed)
    return calls


def fake_answer(monkeypatch, draft):
    def answer(prompt):
        assert '<excerpt page="1">' in prompt
        return draft

    monkeypatch.setattr("app.ai.answering.generate_answer", answer)


def uploaded_tender(client):
    headers = login_headers(client)
    tender_id = upload(client, headers, content=TENDER_PDF).json()["id"]
    return headers, tender_id


def ask(client, headers, tender_id, question="What is the minimum turnover?"):
    return client.post(f"/tenders/{tender_id}/questions", json={"question": question}, headers=headers)


def test_answer_with_page_and_source(client, monkeypatch):
    fake_answer(monkeypatch, AnswerDraft(answer="Rs 50 lakh", found=True, pages=[1]))
    headers, tender_id = uploaded_tender(client)
    response = ask(client, headers, tender_id)
    assert response.status_code == 200
    body = response.json()
    assert body["answer"] == "Rs 50 lakh"
    assert body["pages"] == [1]
    assert "Minimum annual turnover" in body["sources"][0]["text"]


def test_pages_not_in_the_excerpts_are_removed(client, monkeypatch):
    fake_answer(monkeypatch, AnswerDraft(answer="Rs 50 lakh", found=True, pages=[1, 42]))
    headers, tender_id = uploaded_tender(client)
    assert ask(client, headers, tender_id).json()["pages"] == [1]


def test_not_found_answer_has_no_pages(client, monkeypatch):
    fake_answer(monkeypatch, AnswerDraft(answer="Not found in this tender.", found=False, pages=[1]))
    headers, tender_id = uploaded_tender(client)
    body = ask(client, headers, tender_id, "What is the EMD amount?").json()
    assert body["found"] is False
    assert body["pages"] == []
    assert body["sources"] == []


def test_tender_is_indexed_only_once(client, monkeypatch, fake_ai):
    fake_answer(monkeypatch, AnswerDraft(answer="Rs 50 lakh", found=True, pages=[1]))
    headers, tender_id = uploaded_tender(client)
    ask(client, headers, tender_id)
    ask(client, headers, tender_id)
    assert fake_ai == [1, 1, 1]


def test_question_must_not_be_empty(client):
    headers, tender_id = uploaded_tender(client)
    assert ask(client, headers, tender_id, "").status_code == 422


def test_ai_failure_returns_502(client, monkeypatch):
    def broken(texts):
        raise EmbeddingError("The AI service could not process this tender. Please try again.")

    monkeypatch.setattr("app.ai.embeddings.embed_texts", broken)
    headers, tender_id = uploaded_tender(client)
    assert ask(client, headers, tender_id).status_code == 502


def test_users_cannot_ask_about_others_tenders(client):
    _, tender_id = uploaded_tender(client)
    other = login_headers(client, "other@example.com")
    assert ask(client, other, tender_id).status_code == 404


def test_wrong_number_of_embeddings_is_an_error(client, monkeypatch):
    monkeypatch.setattr("app.ai.embeddings.embed_texts", lambda texts: [])
    headers, tender_id = uploaded_tender(client)
    assert ask(client, headers, tender_id).status_code == 502


def test_daily_ai_limit_per_user(client, monkeypatch):
    monkeypatch.setattr("app.core.rate_limit.ai_limiter.limit_per_day", 2)
    fake_answer(monkeypatch, AnswerDraft(answer="Rs 50 lakh", found=True, pages=[1]))
    headers, tender_id = uploaded_tender(client)
    assert ask(client, headers, tender_id).status_code == 200
    assert ask(client, headers, tender_id).status_code == 200
    response = ask(client, headers, tender_id)
    assert response.status_code == 429
    assert "Please try again tomorrow" in response.json()["detail"]
    # another user still has their own allowance
    other = login_headers(client, "other@example.com")
    other_tender = upload(client, other, content=TENDER_PDF).json()["id"]
    assert ask(client, other, other_tender).status_code == 200


def test_someone_elses_tender_does_not_use_the_allowance(client, monkeypatch):
    monkeypatch.setattr("app.core.rate_limit.ai_limiter.limit_per_day", 1)
    fake_answer(monkeypatch, AnswerDraft(answer="Rs 50 lakh", found=True, pages=[1]))
    _, tender_id = uploaded_tender(client)
    other = login_headers(client, "other@example.com")
    assert ask(client, other, tender_id).status_code == 404
    other_tender = upload(client, other, content=TENDER_PDF).json()["id"]
    assert ask(client, other, other_tender).status_code == 200


def test_ai_timeout_returns_502_not_a_crash(client, monkeypatch):
    calls = []

    class TimingOutModels:
        def embed_content(self, **kwargs):
            calls.append(kwargs)
            raise httpx.ReadTimeout("timed out")

    monkeypatch.setattr("app.ai.embeddings.embed_texts", REAL_EMBED_TEXTS)
    monkeypatch.setattr(embeddings, "get_client", lambda: SimpleNamespace(models=TimingOutModels()))
    headers, tender_id = uploaded_tender(client)
    response = ask(client, headers, tender_id)
    assert response.status_code == 502
    assert response.json()["detail"] == "The AI service could not process this tender. Please try again."
    assert len(calls) == 1
