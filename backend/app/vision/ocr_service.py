"""EasyOCR: thread-safe, lazy, per-language singleton loader + text extraction.

Each `easyocr.Reader` is loaded once per language and reused. Non-English
readers are paired with English (EasyOCR's own recommended combination for
most Indic recognition models, since Latin digits/punctuation commonly
appear alongside Indic script text).
"""

import logging
import threading
import time

import easyocr

from app.vision.config import OCR_SUPPORTED_LANGUAGES, get_ocr_cache_dir
from app.vision.exceptions import NoTextDetectedError, OCRModelLoadError, UnsupportedOCRLanguageError

logger = logging.getLogger(__name__)


class OCRLoader:
    """Thread-safe singleton that lazily loads one EasyOCR reader per language."""

    _instance: "OCRLoader | None" = None
    _instance_lock = threading.Lock()

    def __new__(cls) -> "OCRLoader":
        with cls._instance_lock:
            if cls._instance is None:
                instance = super().__new__(cls)
                instance._readers = {}
                instance._load_locks = {}
                instance._locks_guard = threading.Lock()
                cls._instance = instance
            return cls._instance

    def _get_load_lock(self, language_code: str) -> threading.Lock:
        with self._locks_guard:
            if language_code not in self._load_locks:
                self._load_locks[language_code] = threading.Lock()
            return self._load_locks[language_code]

    def get_reader(self, language_code: str) -> easyocr.Reader:
        if language_code not in OCR_SUPPORTED_LANGUAGES:
            raise UnsupportedOCRLanguageError(language_code)

        if language_code in self._readers:
            return self._readers[language_code]

        with self._get_load_lock(language_code):
            if language_code in self._readers:
                return self._readers[language_code]

            lang_list = [language_code] if language_code == "en" else [language_code, "en"]
            cache_dir = get_ocr_cache_dir()

            logger.info("Loading EasyOCR reader", extra={"languages": lang_list})
            started_at = time.perf_counter()
            try:
                reader = easyocr.Reader(lang_list, gpu=False, model_storage_directory=str(cache_dir))
            except Exception as exc:
                logger.exception("Failed to load EasyOCR reader", extra={"language": language_code})
                raise OCRModelLoadError(language_code=language_code, reason=str(exc)) from exc

            load_time_ms = round((time.perf_counter() - started_at) * 1000)
            self._readers[language_code] = reader
            logger.info("EasyOCR reader loaded", extra={"language": language_code, "load_time_ms": load_time_ms})
            return reader

    def is_loaded(self, language_code: str) -> bool:
        return language_code in self._readers


def get_ocr_loader() -> OCRLoader:
    return OCRLoader()


def extract_text(image_path: str, language_code: str) -> tuple[str, list[tuple[str, float]]]:
    """Returns (full_text, [(block_text, confidence), ...])."""
    reader = get_ocr_loader().get_reader(language_code)
    results = reader.readtext(image_path)

    if not results:
        raise NoTextDetectedError()

    blocks = [(text, float(confidence)) for _bbox, text, confidence in results]
    full_text = " ".join(text for text, _confidence in blocks)
    return full_text, blocks
