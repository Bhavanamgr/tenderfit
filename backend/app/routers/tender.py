from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies import CurrentUser
from app.models import TenderDocument
from app.schemas.tender import TenderDetail, TenderRead
from app.services.tender import (
    DuplicateTenderError,
    InvalidUploadError,
    get_tender,
    list_tenders,
    upload_tender,
)

router = APIRouter(prefix="/tenders", tags=["tenders"])
Database = Annotated[Session, Depends(get_db)]


@router.post("", response_model=TenderRead, status_code=status.HTTP_201_CREATED)
def upload(file: UploadFile, current_user: CurrentUser, db: Database) -> TenderDocument:
    try:
        return upload_tender(db, current_user.id, file)
    except DuplicateTenderError as error:
        raise HTTPException(status_code=409, detail="You have already uploaded this PDF") from error
    except InvalidUploadError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@router.get("", response_model=list[TenderRead])
def read_tenders(current_user: CurrentUser, db: Database) -> list[TenderDocument]:
    return list_tenders(db, current_user.id)


@router.get("/{tender_id}", response_model=TenderDetail)
def read_tender(tender_id: int, current_user: CurrentUser, db: Database) -> TenderDocument:
    tender = get_tender(db, current_user.id, tender_id)
    if tender is None:
        raise HTTPException(status_code=404, detail="Tender not found")
    return tender
