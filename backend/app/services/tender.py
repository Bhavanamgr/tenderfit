import hashlib
from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.document_processing.pdf_text import PdfReadError, extract_page_texts
from app.models import DocumentPage, TenderDocument

UPLOAD_DIR = Path("/code/uploads")
MAX_UPLOAD_BYTES = 20 * 1024 * 1024
MAX_PAGES = 300


class InvalidUploadError(Exception):
    pass


class DuplicateTenderError(Exception):
    pass


def clean_filename(name: str | None) -> str:
    name = (name or "").replace("\\", "/").rsplit("/", 1)[-1].strip()
    return name[:255] or "tender.pdf"


def upload_tender(db: Session, user_id: int, upload: UploadFile) -> TenderDocument:
    content = upload.file.read(MAX_UPLOAD_BYTES + 1)
    if len(content) > MAX_UPLOAD_BYTES:
        raise InvalidUploadError("The PDF must be 20 MB or smaller")
    if not content.startswith(b"%PDF-"):
        raise InvalidUploadError("Please upload a PDF file")

    file_hash = hashlib.sha256(content).hexdigest()
    duplicate = db.scalar(
        select(TenderDocument).where(
            TenderDocument.user_id == user_id, TenderDocument.file_hash == file_hash
        )
    )
    if duplicate is not None:
        raise DuplicateTenderError

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    storage_name = f"{uuid4().hex}.pdf"
    path = UPLOAD_DIR / storage_name
    path.write_bytes(content)

    try:
        page_texts = extract_page_texts(path, MAX_PAGES)
    except PdfReadError as error:
        path.unlink(missing_ok=True)
        raise InvalidUploadError(str(error)) from error

    has_text = any(text.strip() for text in page_texts)
    document = TenderDocument(
        user_id=user_id,
        filename=clean_filename(upload.filename),
        storage_name=storage_name,
        file_hash=file_hash,
        page_count=len(page_texts),
        status="ready" if has_text else "no_text",
        pages=[
            DocumentPage(page_number=number, text=text)
            for number, text in enumerate(page_texts, start=1)
        ],
    )
    db.add(document)
    try:
        db.commit()
    except Exception:
        db.rollback()
        path.unlink(missing_ok=True)
        raise
    db.refresh(document)
    return document


def list_tenders(db: Session, user_id: int) -> list[TenderDocument]:
    query = (
        select(TenderDocument)
        .where(TenderDocument.user_id == user_id)
        .order_by(TenderDocument.uploaded_at.desc())
    )
    return list(db.scalars(query))


def get_tender(db: Session, user_id: int, tender_id: int) -> TenderDocument | None:
    return db.scalar(
        select(TenderDocument).where(
            TenderDocument.id == tender_id, TenderDocument.user_id == user_id
        )
    )


def delete_tender(db: Session, tender: TenderDocument) -> None:
    path = UPLOAD_DIR / tender.storage_name
    db.delete(tender)
    db.commit()
    path.unlink(missing_ok=True)
