from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict


class QueryCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    question: str = Field(min_length=1, max_length=2000)


class SourceResponse(BaseModel):
    id: str
    document: str
    page_start: str
    page_end: str


class QueryResponse(BaseModel):
    id: int
    question: str
    answer: str
    sources: list[SourceResponse]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class HistoryResponse(BaseModel):
    items: list[QueryResponse]
    total: int
    page: int
    page_size: int