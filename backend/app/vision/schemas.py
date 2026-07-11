"""Pydantic response contracts for the vision module."""

from pydantic import BaseModel


class OCRTextBlock(BaseModel):
    text: str
    confidence: float


class OCRResponse(BaseModel):
    full_text: str
    blocks: list[OCRTextBlock]
    detected_language: str
    processing_time_ms: int


class ImageTranslationResponse(BaseModel):
    success: bool
    extracted_text: str
    source_language: str
    target_language: str
    translated_text: str
    ocr_confidence: float
    processing_time_ms: int
