"""Configuration for the vision (OCR) module.

EasyOCR does not cover all 11 IndicBridge languages: Malayalam, Gujarati,
Punjabi, and Odia have no EasyOCR recognition model (verified against
`easyocr.config.all_lang_list`). OCR is only offered for the 7 languages it
actually supports rather than silently failing or faking support.
"""

from pathlib import Path

from app.infrastructure.config.settings import BACKEND_ROOT

OCR_SUPPORTED_LANGUAGES: list[str] = ["en", "hi", "ta", "te", "kn", "bn", "mr"]

OCR_CACHE_ROOT = BACKEND_ROOT / "models" / "easyocr"


def get_ocr_cache_dir() -> Path:
    OCR_CACHE_ROOT.mkdir(parents=True, exist_ok=True)
    return OCR_CACHE_ROOT
