from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies import CurrentUser
from app.models import BusinessProfile
from app.schemas.profile import ProfileData
from app.services.profile import get_profile, save_profile

router = APIRouter(prefix="/profile", tags=["profile"])


@router.get("", response_model=ProfileData)
def read_profile(
    current_user: CurrentUser, db: Annotated[Session, Depends(get_db)]
) -> BusinessProfile:
    profile = get_profile(db, current_user.id)
    if profile is None:
        raise HTTPException(status_code=404, detail="Business profile not created yet")
    return profile


@router.put("", response_model=ProfileData)
def update_profile(
    data: ProfileData, current_user: CurrentUser, db: Annotated[Session, Depends(get_db)]
) -> BusinessProfile:
    return save_profile(db, current_user.id, data)
