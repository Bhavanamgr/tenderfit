from fastapi import APIRouter, HTTPException

from app.ai.answering import AnswerError
from app.ai.embeddings import EmbeddingError
from app.dependencies import AiRequest, Database
from app.routers.tender import OwnTender
from app.schemas.question import AnswerRead, QuestionCreate, SourceRead
from app.services.search import QuestionError, ask_question

router = APIRouter(prefix="/tenders", tags=["questions"])


@router.post("/{tender_id}/questions", response_model=AnswerRead)
def ask(data: QuestionCreate, tender: OwnTender, db: Database, _: AiRequest) -> AnswerRead:
    try:
        draft, chunks = ask_question(db, tender, data.question)
    except QuestionError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    except (EmbeddingError, AnswerError) as error:
        raise HTTPException(status_code=502, detail=str(error)) from error

    sources = [
        SourceRead(page_number=chunk.page_number, text=chunk.text)
        for chunk in chunks
        if chunk.page_number in draft.pages
    ]
    return AnswerRead(answer=draft.answer, found=draft.found, pages=draft.pages, sources=sources)
