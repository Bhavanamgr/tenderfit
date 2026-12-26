from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class TenderRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    filename: str
    status: str
    page_count: int | None
    uploaded_at: datetime


class PageRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    page_number: int
    text: str


class TenderDetail(TenderRead):
    pages: list[PageRead]


class RequirementRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    category: str
    description: str
    is_mandatory: bool
    page_number: int
    source_quote: str
    amount_rupees: Decimal | None
    years: int | None
    certificate_name: str | None
    quote_verified: bool
    review_status: str
