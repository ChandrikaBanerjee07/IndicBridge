"""Pydantic response models for the languages endpoint (API boundary contracts)."""

from pydantic import BaseModel


class LanguageResponse(BaseModel):
    code: str
    display_name: str
    native_name: str

    model_config = {
        "json_schema_extra": {"examples": [{"code": "hi", "display_name": "Hindi", "native_name": "हिन्दी"}]}
    }
