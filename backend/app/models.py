from pydantic import BaseModel, Field, field_validator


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
