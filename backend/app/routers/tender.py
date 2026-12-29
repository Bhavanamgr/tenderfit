from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.ai.extraction import ExtractionError
from app.database.session import get_db
from app.dependencies import CurrentUser
from app.models import ExtractedRequirement, TenderDocument
from app.schemas.tender import RequirementRead, TenderDetail, TenderRead
from app.services.requirements import run_extraction
from app.services.tender import (
    DuplicateTenderError,
    InvalidUploadError,
    delete_tender,
    get_tender,
    list_tenders,
    upload_tender,
)

router = APIRouter(prefix="/tenders", tags=["tenders"])
Database = Annotated[Session, Depends(get_db)]


def get_own_tender(tender_id: int, current_user: CurrentUser, db: Database) -> TenderDocument:
    tender = get_tender(db, current_user.id, tender_id)
    if tender is None:
        raise HTTPException(status_code=404, detail="Tender not found")
    return tender


OwnTender = Annotated[TenderDocument, Depends(get_own_tender)]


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
def read_tender(tender: OwnTender) -> TenderDocument:
    return tender


@router.delete("/{tender_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete(tender: OwnTender, db: Database) -> None:
    delete_tender(db, tender)


@router.post("/{tender_id}/extract", response_model=list[RequirementRead])
def extract(tender: OwnTender, db: Database) -> list[ExtractedRequirement]:
    if tender.status != "ready":
        raise HTTPException(status_code=400, detail="This tender has no readable text")
    try:
        return run_extraction(db, tender)
    except ExtractionError as error:
        raise HTTPException(status_code=502, detail=str(error)) from error


@router.get("/{tender_id}/requirements", response_model=list[RequirementRead])
def read_requirements(tender: OwnTender) -> list[ExtractedRequirement]:
    return tender.requirements
