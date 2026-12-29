from datetime import datetime

from pydantic import BaseModel


class RecentCheck(BaseModel):
    tender_id: int
    filename: str
    overall_result: str
    checked_at: datetime


class DashboardRead(BaseModel):
    total_tenders: int
    checked_tenders: int
    eligible: int
    not_eligible: int
    unclear: int
    recent: list[RecentCheck]
