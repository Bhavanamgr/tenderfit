from pydantic import BaseModel, Field


class QuestionCreate(BaseModel):
    question: str = Field(min_length=3, max_length=500)


class SourceRead(BaseModel):
    page_number: int
    text: str


class AnswerRead(BaseModel):
    answer: str
    found: bool
    pages: list[int]
    sources: list[SourceRead]
