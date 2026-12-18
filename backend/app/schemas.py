"""Schémas Pydantic : ce qui entre et sort de l'API."""
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class DocumentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    filename: str
    content_type: str
    size_bytes: int
    n_pages: int
    n_chunks: int
    uploaded_at: datetime


class AskIn(BaseModel):
    question: str = Field(min_length=3, max_length=2000)
    document_ids: list[int] | None = Field(
        default=None, description="Limiter la recherche à certains documents"
    )


class SourceOut(BaseModel):
    number: int
    document_id: int
    filename: str
    page: int
    excerpt: str
    score: float


class AskOut(BaseModel):
    answer: str
    sources: list[SourceOut]
    latency_ms: int


class StatsOut(BaseModel):
    documents: int
    chunks: int
    questions: int
    avg_latency_ms: float
