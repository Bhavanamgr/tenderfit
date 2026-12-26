from fastapi import APIRouter, HTTPException, status

from app.dependencies import CurrentUser
from app.models import TenderAnalysis
from app.routers.tender import Database, OwnTender
from app.schemas.analysis import AnalysisRead
from app.services.analysis import AnalysisError, list_analyses, run_analysis

router = APIRouter(prefix="/tenders", tags=["analyses"])


@router.post("/{tender_id}/analyses", response_model=AnalysisRead, status_code=status.HTTP_201_CREATED)
def create_analysis(tender: OwnTender, current_user: CurrentUser, db: Database) -> TenderAnalysis:
    try:
        return run_analysis(db, tender, current_user.id)
    except AnalysisError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@router.get("/{tender_id}/analyses", response_model=list[AnalysisRead])
def read_analyses(tender: OwnTender, db: Database) -> list[TenderAnalysis]:
    return list_analyses(db, tender.id)
