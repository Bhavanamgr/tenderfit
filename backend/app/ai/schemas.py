from typing import Literal

from pydantic import BaseModel, Field

Category = Literal[
    "turnover", "experience", "certification", "similar_work", "registration", "other"
]


class RequirementDraft(BaseModel):
    category: Category
    description: str = Field(description="The requirement in one short, plain-English sentence")
    is_mandatory: bool
    page_number: int = Field(ge=1)
    source_quote: str = Field(description="Words copied exactly from that page, at most 40 words")
    amount_rupees: int | None = Field(default=None, ge=0, description="Money amount in whole rupees")
    years: int | None = Field(default=None, ge=0, le=100, description="Number of years")
    certificate_name: str | None = None


class ExtractionResult(BaseModel):
    requirements: list[RequirementDraft]
