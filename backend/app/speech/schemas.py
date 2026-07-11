"""Pydantic response contracts for the speech module."""

from pydantic import BaseModel


class TranscriptionResponse(BaseModel):
    text: str
    whisper_detected_language: str | None
    duration_seconds: float
    processing_time_ms: int


class SpeechTranslationResponse(BaseModel):
    success: bool
    transcribed_text: str
    source_language: str
    target_language: str
    translated_text: str
    whisper_detected_language: str | None
    audio_base64: str
    audio_format: str = "wav"
    processing_time_ms: int


class SynthesisResponse(BaseModel):
    success: bool
    audio_base64: str
    audio_format: str = "wav"
    processing_time_ms: int
