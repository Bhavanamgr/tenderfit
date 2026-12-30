from fastapi import APIRouter, HTTPException

from app.dependencies import CurrentUser, Database
from app.models import BusinessProfile
from app.schemas.profile import ProfileData, ProfileInput
from app.services.profile import get_profile, save_profile

router = APIRouter(prefix="/profile", tags=["profile"])


@router.get("", response_model=ProfileData)
def read_profile(current_user: CurrentUser, db: Database) -> BusinessProfile:
    profile = get_profile(db, current_user.id)
    if profile is None:
        raise HTTPException(status_code=404, detail="Business profile not created yet")
    return profile


@router.put("", response_model=ProfileData)
def update_profile(data: ProfileInput, current_user: CurrentUser, db: Database) -> BusinessProfile:
    return save_profile(db, current_user.id, data)
