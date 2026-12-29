from fastapi import APIRouter

from app.dependencies import CurrentUser
from app.routers.tender import Database
from app.schemas.dashboard import DashboardRead
from app.services.dashboard import get_dashboard

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("", response_model=DashboardRead)
def read_dashboard(current_user: CurrentUser, db: Database) -> DashboardRead:
    return get_dashboard(db, current_user.id)
