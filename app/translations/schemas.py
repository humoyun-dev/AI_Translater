from pydantic import BaseModel, Field
from typing import Optional


class TranslationRequest(BaseModel):
    source_lang: str = Field(min_length=2, max_length=32)
    target_lang: str = Field(min_length=2, max_length=32)
    genre: str = Field(min_length=2, max_length=64)
    user_id: int


class TranslationResponse(BaseModel):
    job_id: int
    status: str
    translated_file_path: Optional[str] = None
