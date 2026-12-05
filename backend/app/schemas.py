from datetime import datetime
from pydantic import BaseModel, Field


class SearchParams(BaseModel):
    host: str = Field(default="", max_length=500)
    username: str = Field(default="", max_length=200)
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=50, ge=1, le=200)


class CredentialRow(BaseModel):
    host: str
    username: str
    password: str

    model_config = {"from_attributes": True}


class SearchResponse(BaseModel):
    total: int
    page: int
    page_size: int
    rows: list[CredentialRow]


class StatsResponse(BaseModel):
    total_records: int
    total_size: str
    file_count: int


class ImportLog(BaseModel):
    id: int
    filename: str
    status: str  # running / success / failed
    total_rows: int | None = None
    inserted_rows: int | None = None
    error_message: str | None = None
    started_at: datetime
    finished_at: datetime | None = None


class ImportResponse(BaseModel):
    message: str
    log_id: int