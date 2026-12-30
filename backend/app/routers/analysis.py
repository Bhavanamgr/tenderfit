from fastapi import APIRouter, HTTPException, status

from app.dependencies import CurrentUser, Database
from app.routers.tender import OwnTender
from app.schemas.analysis import AnalysisRead, ConfirmationUpdate
from app.services.analysis import (
    AnalysisError,
    ResultNotFoundError,
    check_freshness,
    list_analyses,
    run_analysis,
    set_confirmation,
)

router = APIRouter(prefix="/tenders", tags=["analyses"])


@router.post("/{tender_id}/analyses", response_model=AnalysisRead, status_code=status.HTTP_201_CREATED)
def create_analysis(tender: OwnTender, current_user: CurrentUser, db: Database) -> AnalysisRead:
    try:
        analysis = run_analysis(db, tender, current_user.id)
    except AnalysisError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    return check_freshness(db, tender, analysis)


@router.get("/{tender_id}/analyses", response_model=list[AnalysisRead])
def read_analyses(tender: OwnTender, db: Database) -> list[AnalysisRead]:
    return [check_freshness(db, tender, analysis) for analysis in list_analyses(db, tender.id)]


@router.put(
    "/{tender_id}/analyses/{analysis_id}/results/{result_id}/confirmation",
    response_model=AnalysisRead,
)
def update_confirmation(
    analysis_id: int, result_id: int, data: ConfirmationUpdate, tender: OwnTender, db: Database
) -> AnalysisRead:
    try:
        analysis = set_confirmation(db, tender, analysis_id, result_id, data.confirmed)
    except ResultNotFoundError as error:
        raise HTTPException(status_code=404, detail="Result not found") from error
    except AnalysisError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    return check_freshness(db, tender, analysis)
