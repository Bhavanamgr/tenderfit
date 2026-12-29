import pytest


def make_pdf(text: str) -> bytes:
    stream = f"BT /F1 12 Tf 72 720 Td ({text}) Tj ET".encode()
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R"
        b" /Resources << /Font << /F1 5 0 R >> >> >>",
        b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    pdf = b"%PDF-1.4\n"
    offsets = []
    for number, body in enumerate(objects, start=1):
        offsets.append(len(pdf))
        pdf += f"{number} 0 obj\n".encode() + body + b"\nendobj\n"
    xref = len(pdf)
    pdf += f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode()
    pdf += b"".join(f"{offset:010d} 00000 n \n".encode() for offset in offsets)
    pdf += f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    return pdf


TENDER_PDF = make_pdf("Minimum annual turnover Rs 50 lakh")


@pytest.fixture(autouse=True)
def temporary_upload_folder(monkeypatch, tmp_path):
    monkeypatch.setattr("app.services.tender.UPLOAD_DIR", tmp_path)


def login_headers(client, email="owner@example.com"):
    client.post("/auth/register", json={"email": email, "password": "Practice123"})
    login = client.post("/auth/login", data={"username": email, "password": "Practice123"})
    return {"Authorization": f"Bearer {login.json()['access_token']}"}


def upload(client, headers, content=TENDER_PDF, name="tender.pdf"):
    return client.post("/tenders", files={"file": (name, content, "application/pdf")}, headers=headers)


def test_upload_needs_login(client):
    assert client.post("/tenders", files={"file": ("t.pdf", TENDER_PDF)}).status_code == 401


def test_upload_saves_text_page_by_page(client):
    headers = login_headers(client)
    response = upload(client, headers)
    assert response.status_code == 201
    assert response.json()["status"] == "ready"
    assert response.json()["page_count"] == 1

    detail = client.get(f"/tenders/{response.json()['id']}", headers=headers).json()
    assert detail["pages"][0]["page_number"] == 1
    assert "Minimum annual turnover" in detail["pages"][0]["text"]


def test_same_pdf_cannot_be_uploaded_twice(client):
    headers = login_headers(client)
    upload(client, headers)
    assert upload(client, headers).status_code == 409


def test_non_pdf_file_is_rejected(client):
    response = upload(client, login_headers(client), content=b"just text", name="fake.pdf")
    assert response.status_code == 400


def test_users_cannot_open_each_others_tenders(client):
    tender_id = upload(client, login_headers(client)).json()["id"]
    other = login_headers(client, "other@example.com")
    assert client.get(f"/tenders/{tender_id}", headers=other).status_code == 404
    assert client.get("/tenders", headers=other).json() == []


def test_owner_can_delete_a_tender(client, tmp_path):
    headers = login_headers(client)
    tender_id = upload(client, headers).json()["id"]
    assert list(tmp_path.iterdir())

    assert client.delete(f"/tenders/{tender_id}", headers=headers).status_code == 204
    assert client.get(f"/tenders/{tender_id}", headers=headers).status_code == 404
    assert client.get("/tenders", headers=headers).json() == []
    assert not list(tmp_path.iterdir())


def test_users_cannot_delete_each_others_tenders(client):
    tender_id = upload(client, login_headers(client)).json()["id"]
    other = login_headers(client, "other@example.com")
    assert client.delete(f"/tenders/{tender_id}", headers=other).status_code == 404
