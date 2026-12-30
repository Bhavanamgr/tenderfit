from datetime import datetime

from pydantic import BaseModel, ConfigDict


class EligibilityResultRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    category: str
    description: str
    page_number: int
    source_quote: str
    is_mandatory: bool
    result: str
    explanation: str
    user_confirmed: bool


class AnalysisRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    overall_result: str
    created_at: datetime
    results: list[EligibilityResultRead]
    # True when the profile or the requirements changed after this check, so it should be run again.
    profile_changed: bool = False
    requirements_changed: bool = False


class ConfirmationUpdate(BaseModel):
    confirmed: bool
