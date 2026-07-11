"""Pydantic request/response contracts for the translation API.

Each schema carries a `json_schema_extra` example so FastAPI's generated
OpenAPI docs (/docs) show realistic request/response bodies without any
extra route-level wiring.
"""

from pydantic import BaseModel, Field, field_validator


class TranslationRequest(BaseModel):
    source_language: str = Field(
        ...,
        description="Source language code, e.g. 'en', 'bn'. Pass 'auto' to detect it from the text.",
    )
    target_language: str = Field(..., description="Target language code, e.g. 'ta'")
    text: str = Field(..., min_length=1, max_length=10_000)

    @field_validator("text")
    @classmethod
    def text_must_not_be_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("text must not be empty or whitespace-only")
        return value

    model_config = {
        "json_schema_extra": {
            "examples": [
                {"source_language": "bn", "target_language": "ta", "text": "তুমি কেমন আছো?"},
                {"source_language": "auto", "target_language": "hi", "text": "How are you?"},
            ]
        }
    }


class TranslationResponse(BaseModel):
    success: bool
    source_language: str = Field(description="Resolved source language code (never 'auto' in the response)")
    target_language: str
    original_text: str
    translated_text: str
    model: str
    translation_direction: str = Field(description="Human-readable direction, e.g. 'Indic → Indic'")
    processing_time_ms: int
    cache_hit: bool
    timestamp: str = Field(description="ISO 8601 UTC timestamp of the response")
    detected_language: str | None = Field(
        default=None, description="Set only when the request used source_language='auto'"
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "success": True,
                    "source_language": "bn",
                    "target_language": "ta",
                    "original_text": "তুমি কেমন আছো?",
                    "translated_text": "நீங்கள் எப்படி இருக்கிறீர்கள்?",
                    "model": "IndicTrans2",
                    "translation_direction": "Indic → Indic",
                    "processing_time_ms": 612,
                    "cache_hit": False,
                    "timestamp": "2026-07-09T18:45:01.265000+00:00",
                    "detected_language": None,
                }
            ]
        }
    }


class BatchTranslationRequest(BaseModel):
    source_language: str = Field(..., description="Pass 'auto' to detect each text's language individually")
    target_language: str
    texts: list[str] = Field(..., min_length=1, max_length=50)

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "source_language": "en",
                    "target_language": "hi",
                    "texts": ["Good morning", "How are you?", "Thank you very much"],
                }
            ]
        }
    }


class BatchTranslationResponse(BaseModel):
    success: bool
    source_language: str
    target_language: str
    original_texts: list[str]
    translations: list[str]
    model: str
    translation_direction: str
    processing_time_ms: int
    timestamp: str

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "success": True,
                    "source_language": "en",
                    "target_language": "hi",
                    "original_texts": ["Good morning", "How are you?"],
                    "translations": ["सुप्रभात।", "आप कैसे हैं?"],
                    "model": "IndicTrans2",
                    "translation_direction": "English → Indic",
                    "processing_time_ms": 916,
                    "timestamp": "2026-07-09T18:58:40.964000+00:00",
                }
            ]
        }
    }


class LanguageDetectionRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=10_000)

    model_config = {"json_schema_extra": {"examples": [{"text": "இது தமிழில் ஒரு வாக்கியம்."}]}}


class LanguageDetectionResponse(BaseModel):
    detected_language: str
    confidence: float

    model_config = {
        "json_schema_extra": {"examples": [{"detected_language": "ta", "confidence": 0.9998}]}
    }


class TranslationAnalysisRequest(BaseModel):
    source_language: str
    target_language: str
    text: str = Field(..., min_length=1, max_length=2_000)
    num_alternatives: int = Field(default=3, ge=1, le=5)


class TranslationAnalysisResponse(BaseModel):
    success: bool
    source_language: str
    target_language: str
    translated_text: str
    alternatives: list[str] = Field(description="Next-best beam candidates, not formal/informal variants")
    confidence: float = Field(description="Model's own beam-search confidence for its top output, 0-1")
    back_translation: str = Field(description="translated_text translated back to the source language")
    similarity_score: float = Field(description="difflib similarity between the original and the back-translation, 0-1")

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "success": True,
                    "source_language": "bn",
                    "target_language": "ta",
                    "translated_text": "நீங்கள் எப்படி இருக்கிறீர்கள்?",
                    "alternatives": ["நீங்கள் எப்படி இருக்கிறீர்கள்", "நீ எப்படி இருக்கிறாய்?"],
                    "confidence": 0.91,
                    "back_translation": "তুমি কেমন আছো?",
                    "similarity_score": 0.95,
                }
            ]
        }
    }


class WarmupResponse(BaseModel):
    success: bool
    directions_loaded: list[str]
    already_loaded: list[str]
    newly_loaded: list[str]
    total_time_ms: int

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "success": True,
                    "directions_loaded": ["en-indic", "indic-en", "indic-indic"],
                    "already_loaded": [],
                    "newly_loaded": ["en-indic", "indic-en", "indic-indic"],
                    "total_time_ms": 7431,
                }
            ]
        }
    }
