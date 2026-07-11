"""Pydantic response contracts for the document translation module."""

from pydantic import BaseModel


class DocumentTranslationResponse(BaseModel):
    success: bool
    source_language: str
    target_language: str
    original_filename: str
    output_format: str
    paragraph_count: int
    character_count: int
    processing_time_ms: int
    document_base64: str
