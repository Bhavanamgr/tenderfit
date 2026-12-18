from datetime import datetime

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
