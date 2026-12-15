from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

BusinessType = Literal[
    "proprietorship", "partnership", "llp", "private_limited", "public_limited", "other"
]


class ProfileSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class TurnoverData(ProfileSchema):
    year_start: int = Field(ge=2000, le=2100)
    amount: Decimal = Field(ge=0, max_digits=15, decimal_places=2)


class CertificationData(ProfileSchema):
    name: str = Field(min_length=1, max_length=200)
    number: str | None = Field(default=None, max_length=100)
    valid_until: date | None = None


class ProjectData(ProfileSchema):
    title: str = Field(min_length=1, max_length=300)
    category: str = Field(min_length=1, max_length=100)
    value: Decimal = Field(ge=0, max_digits=15, decimal_places=2)
    completed_on: date | None = None


class ProfileData(ProfileSchema):
    name: str = Field(min_length=1, max_length=200)
    business_type: BusinessType
    started_on: date | None = None
    gstin: str | None = Field(default=None, pattern=r"^[0-9A-Z]{15}$")
    udyam_number: str | None = Field(default=None, max_length=30)
    turnovers: list[TurnoverData] = []
    certifications: list[CertificationData] = []
    projects: list[ProjectData] = []

    @field_validator("turnovers")
    @classmethod
    def each_year_only_once(cls, turnovers: list[TurnoverData]) -> list[TurnoverData]:
        years = [turnover.year_start for turnover in turnovers]
        if len(years) != len(set(years)):
            raise ValueError("Each financial year can appear only once")
        return turnovers
