from typing import Any

from pydantic import BaseModel, Field


class RAGIngestTextRequest(BaseModel):
    text: str = Field(..., min_length=1)
    source: str = "inline"
    subtopic_id: int | None = None
    topic_id: int | None = None
    area_id: int | None = None
    title: str | None = None


class RAGIngestResponse(BaseModel):
    source: str
    chunks_indexed: int
    chunk_ids: list[str]


class RAGSearchRequest(BaseModel):
    query: str = Field(..., min_length=1)
    top_k: int = Field(default=5, ge=1, le=20)
    subtopic_id: int | None = None
    topic_id: int | None = None
    area_id: int | None = None


class RAGSearchResultItem(BaseModel):
    id: str
    text: str
    score: float
    metadata: dict[str, Any] = Field(default_factory=dict)


class RAGSearchResponse(BaseModel):
    query: str
    results: list[RAGSearchResultItem]


class RAGStatsResponse(BaseModel):
    collection: str
    persist_directory: str
    embedding_model: str
    chunk_count: int
    embedding_dimension: int
