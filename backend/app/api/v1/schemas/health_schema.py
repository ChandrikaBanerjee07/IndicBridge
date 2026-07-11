"""Pydantic response models for the health endpoint (API boundary contracts)."""

from pydantic import BaseModel


class HealthResponse(BaseModel):
    api: str
    mongodb: str
    translation_engine: str
    models_loaded: int
    cache_size: int
    device: str

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "api": "healthy",
                    "mongodb": "healthy",
                    "translation_engine": "loaded",
                    "models_loaded": 3,
                    "cache_size": 512,
                    "device": "cpu",
                }
            ]
        }
    }
