from datetime import date
from decimal import Decimal

from sqlalchemy import ForeignKey, Numeric, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class BusinessProfile(Base):
    __tablename__ = "business_profiles"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True)
    name: Mapped[str] = mapped_column(String(200))
    business_type: Mapped[str] = mapped_column(String(50))
    started_on: Mapped[date | None]
    gstin: Mapped[str | None] = mapped_column(String(15))
    udyam_number: Mapped[str | None] = mapped_column(String(30))

    turnovers: Mapped[list["BusinessTurnover"]] = relationship(cascade="all, delete-orphan")
    certifications: Mapped[list["BusinessCertification"]] = relationship(
        cascade="all, delete-orphan"
    )
    projects: Mapped[list["BusinessProject"]] = relationship(cascade="all, delete-orphan")


class BusinessTurnover(Base):
    __tablename__ = "business_turnovers"
    __table_args__ = (UniqueConstraint("profile_id", "year_start"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    profile_id: Mapped[int] = mapped_column(ForeignKey("business_profiles.id", ondelete="CASCADE"))
    year_start: Mapped[int]
    amount: Mapped[Decimal] = mapped_column(Numeric(15, 2))


class BusinessCertification(Base):
    __tablename__ = "business_certifications"

    id: Mapped[int] = mapped_column(primary_key=True)
    profile_id: Mapped[int] = mapped_column(
        ForeignKey("business_profiles.id", ondelete="CASCADE"), index=True
    )
    name: Mapped[str] = mapped_column(String(200))
    number: Mapped[str | None] = mapped_column(String(100))
    valid_until: Mapped[date | None]


class BusinessProject(Base):
    __tablename__ = "business_projects"

    id: Mapped[int] = mapped_column(primary_key=True)
    profile_id: Mapped[int] = mapped_column(
        ForeignKey("business_profiles.id", ondelete="CASCADE"), index=True
    )
    title: Mapped[str] = mapped_column(String(300))
    category: Mapped[str] = mapped_column(String(100))
    value: Mapped[Decimal] = mapped_column(Numeric(15, 2))
    completed_on: Mapped[date | None]
