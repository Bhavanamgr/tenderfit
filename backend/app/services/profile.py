from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import (
    BusinessCertification,
    BusinessProfile,
    BusinessProject,
    BusinessTurnover,
)
from app.schemas.profile import ProfileData


def get_profile(db: Session, user_id: int) -> BusinessProfile | None:
    return db.scalar(select(BusinessProfile).where(BusinessProfile.user_id == user_id))


def save_profile(db: Session, user_id: int, data: ProfileData) -> BusinessProfile:
    profile = get_profile(db, user_id) or BusinessProfile(user_id=user_id)

    simple_fields = data.model_dump(exclude={"turnovers", "certifications", "projects"})
    for field, value in simple_fields.items():
        setattr(profile, field, value)

    # Delete the old rows first, so the same year can be saved again.
    profile.turnovers = []
    profile.certifications = []
    profile.projects = []
    db.add(profile)
    db.flush()

    profile.turnovers = [BusinessTurnover(**row.model_dump()) for row in data.turnovers]
    profile.certifications = [
        BusinessCertification(**row.model_dump()) for row in data.certifications
    ]
    profile.projects = [BusinessProject(**row.model_dump()) for row in data.projects]
    db.commit()
    return profile
