"""Configuration for the IndicTrans2 translation engine.

All tunables (device, generation parameters, cache size, input limits) are
read through TranslationSettings so nothing in the module hardcodes them.
Env vars are prefixed TRANSLATION_ (e.g. TRANSLATION_DEVICE=cpu).
"""

from enum import Enum
from functools import lru_cache
from pathlib import Path

import torch
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class ModelDirection(str, Enum):
    """The three translation directions IndicTrans2 ships distilled models for.

    Indic<->Indic translation is handled by a dedicated direct model rather
    than pivoting through English, which is both faster and more accurate.
    """

    EN_INDIC = "en-indic"
    INDIC_EN = "indic-en"
    INDIC_INDIC = "indic-indic"


MODEL_REPOSITORIES: dict[ModelDirection, str] = {
    ModelDirection.EN_INDIC: "ai4bharat/indictrans2-en-indic-dist-200M",
    ModelDirection.INDIC_EN: "ai4bharat/indictrans2-indic-en-dist-200M",
    ModelDirection.INDIC_INDIC: "ai4bharat/indictrans2-indic-indic-dist-320M",
}

# backend/app/translation/config.py -> parents[2] is backend/
BACKEND_ROOT = Path(__file__).resolve().parents[2]
MODEL_CACHE_ROOT = BACKEND_ROOT / "models" / "indictrans2"

MODEL_CACHE_SUBDIRS: dict[ModelDirection, str] = {
    ModelDirection.EN_INDIC: "en-indic",
    ModelDirection.INDIC_EN: "indic-en",
    ModelDirection.INDIC_INDIC: "indic-indic",
}


def resolve_model_direction(source_lang: str, target_lang: str) -> ModelDirection:
    """Pick which of the three IndicTrans2 models a language pair requires."""
    if source_lang == "en":
        return ModelDirection.EN_INDIC
    if target_lang == "en":
        return ModelDirection.INDIC_EN
    return ModelDirection.INDIC_INDIC


_DIRECTION_LABELS: dict[ModelDirection, str] = {
    ModelDirection.EN_INDIC: "English → Indic",
    ModelDirection.INDIC_EN: "Indic → English",
    ModelDirection.INDIC_INDIC: "Indic → Indic",
}


def describe_translation_direction(source_lang: str, target_lang: str) -> str:
    """Human-readable direction label for API responses and logs."""
    if source_lang == target_lang:
        return "No translation needed"
    return _DIRECTION_LABELS[resolve_model_direction(source_lang, target_lang)]


def get_model_cache_dir(direction: ModelDirection) -> Path:
    """Local directory a direction's model is downloaded to/loaded from.

    Passing this to `from_pretrained(cache_dir=...)` means Hugging Face only
    hits the network the first time; every subsequent load resolves from disk.
    """
    cache_dir = MODEL_CACHE_ROOT / MODEL_CACHE_SUBDIRS[direction]
    cache_dir.mkdir(parents=True, exist_ok=True)
    return cache_dir


class TranslationSettings(BaseSettings):
    device: str = "auto"  # "auto" | "cpu" | "cuda"
    max_sequence_length: int = 256  # token budget passed to the tokenizer/generate()
    num_beams: int = 5
    batch_size: int = 8
    cache_size: int = 512
    max_input_chars: int = 5000
    chunk_max_chars: int = 300  # texts longer than this are split at sentence boundaries before inference
    # Gated IndicTrans2 repos require an access-approved HF account. Read from
    # the standard HF_TOKEN name (no TRANSLATION_ prefix) so it lines up with
    # huggingface_hub's own convention.
    hf_token: str | None = Field(default=None, validation_alias="HF_TOKEN")

    model_config = SettingsConfigDict(
        env_prefix="TRANSLATION_",
        env_file=BACKEND_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def resolved_device(self) -> str:
        if self.device == "auto":
            return "cuda" if torch.cuda.is_available() else "cpu"
        return self.device


@lru_cache
def get_translation_settings() -> TranslationSettings:
    return TranslationSettings()
