from typing import Literal
from pydantic import BaseModel, Field, field_validator


DocType = Literal["requirements", "tech_spec", "architecture", "notes"]


class CleanTextRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=200_000)

    @field_validator("text")
    @classmethod
    def must_not_be_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Text input cannot be empty or whitespace only.")
        return value


class CleaningStats(BaseModel):
    original_length: int
    cleaned_length: int
    chars_removed: int
    original_lines: int
    cleaned_lines: int
    html_tags_stripped: int
    invisible_chars_removed: int
    operations_applied: list[str]


class CleanTextResponse(BaseModel):
    cleaned_text: str
    stats: CleaningStats


class ChunkProcessRequest(BaseModel):
    doc_title: str = Field(default="Untitled Document", min_length=1, max_length=200)
    doc_type: DocType = "requirements"
    text: str = Field(..., min_length=1, max_length=200_000)
    chunk_size: int = Field(default=400, ge=100, le=2000)
    chunk_overlap: int = Field(default=60, ge=0, le=400)

    @field_validator("doc_title", "text")
    @classmethod
    def field_not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Field cannot be empty or whitespace only.")
        return value


class TextChunk(BaseModel):
    chunk_id: str
    doc_title: str
    doc_type: DocType
    section: str
    content: str
    char_count: int
    vector_dim: int = 0
    top_terms: list[str] = Field(default_factory=list)


class ChunkProcessResponse(BaseModel):
    index_id: str
    doc_title: str
    doc_type: DocType
    cleaned_text: str
    stats: CleaningStats
    chunks: list[TextChunk]
    vocab_size: int


class VectorSearchRequest(BaseModel):
    index_id: str = Field(..., min_length=1)
    query: str = Field(..., min_length=1, max_length=1000)
    top_k: int = Field(default=3, ge=1, le=10)

    @field_validator("query")
    @classmethod
    def query_not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Query cannot be empty or whitespace only.")
        return value


class SearchResult(BaseModel):
    chunk_id: str
    doc_title: str
    doc_type: DocType
    section: str
    content: str
    score: float
    matched_terms: list[str] = Field(default_factory=list)


class VectorSearchResponse(BaseModel):
    index_id: str
    query: str
    results: list[SearchResult]
