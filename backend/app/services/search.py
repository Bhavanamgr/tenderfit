from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.ai import answering, embeddings
from app.document_processing.chunking import split_page_text
from app.models import PageChunk, TenderDocument

TOP_CHUNKS = 5


class QuestionError(Exception):
    pass


def index_tender(db: Session, tender: TenderDocument) -> int:
    pieces = [
        (page.page_number, chunk_text)
        for page in tender.pages
        for chunk_text in split_page_text(page.text)
    ]
    if not pieces:
        raise QuestionError("This tender has no readable text.")

    vectors = embeddings.embed_texts([chunk_text for _, chunk_text in pieces])
    # some embedding models return one combined vector for a list of texts
    if len(vectors) != len(pieces):
        raise embeddings.EmbeddingError(
            f"Expected {len(pieces)} embeddings but got {len(vectors)}. Check GEMINI_EMBEDDING_MODEL."
        )
    db.execute(delete(PageChunk).where(PageChunk.document_id == tender.id))
    db.add_all(
        PageChunk(document_id=tender.id, page_number=page_number, text=chunk_text, embedding=vector)
        for (page_number, chunk_text), vector in zip(pieces, vectors, strict=True)
    )
    db.commit()
    return len(pieces)


def is_indexed(db: Session, tender: TenderDocument) -> bool:
    count = db.scalar(select(func.count()).where(PageChunk.document_id == tender.id))
    return bool(count)


def find_relevant_chunks(db: Session, tender: TenderDocument, question: str) -> list[PageChunk]:
    [question_vector] = embeddings.embed_texts([question])
    query = (
        select(PageChunk)
        .where(PageChunk.document_id == tender.id)
        .order_by(PageChunk.embedding.cosine_distance(question_vector))
        .limit(TOP_CHUNKS)
    )
    return list(db.scalars(query))


def ask_question(db: Session, tender: TenderDocument, question: str) -> tuple[answering.AnswerDraft, list[PageChunk]]:
    if tender.status != "ready":
        raise QuestionError("This tender has no readable text.")
    if not is_indexed(db, tender):
        index_tender(db, tender)
    chunks = find_relevant_chunks(db, tender, question)
    return answering.answer_question(question, chunks), chunks
