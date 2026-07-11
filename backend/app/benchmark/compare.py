"""Model comparison: IndicTrans2 vs Google Translate API (Module 7, optional).

Google Translate only runs if `GOOGLE_TRANSLATE_API_KEY` is configured (see
config.py) — otherwise that side is honestly reported as unavailable, never
faked.
"""

import time

import requests

from app.benchmark.config import get_benchmark_settings
from app.translation.translator import get_translation_service

_GOOGLE_TRANSLATE_ENDPOINT = "https://translation.googleapis.com/language/translate/v2"


def _run_indictrans2(text: str, source_lang: str, target_lang: str) -> dict:
    service = get_translation_service()
    started_at = time.perf_counter()
    try:
        result = service.translate(text, source_lang, target_lang)
        latency_ms = (time.perf_counter() - started_at) * 1000
        return {
            "engine": "IndicTrans2",
            "translated_text": result.translated_text,
            "latency_ms": round(latency_ms, 2),
            "available": True,
            "error": None,
        }
    except Exception as exc:
        return {
            "engine": "IndicTrans2",
            "translated_text": None,
            "latency_ms": None,
            "available": False,
            "error": str(exc),
        }


def _run_google_translate(text: str, source_lang: str, target_lang: str) -> dict:
    settings = get_benchmark_settings()
    if not settings.google_translate_api_key:
        return {
            "engine": "Google Translate",
            "translated_text": None,
            "latency_ms": None,
            "available": False,
            "error": "GOOGLE_TRANSLATE_API_KEY is not configured — set it in backend/.env to enable this comparison.",
        }

    started_at = time.perf_counter()
    try:
        response = requests.post(
            _GOOGLE_TRANSLATE_ENDPOINT,
            params={"key": settings.google_translate_api_key},
            data={"q": text, "source": source_lang, "target": target_lang, "format": "text"},
            timeout=10,
        )
        response.raise_for_status()
        translated_text = response.json()["data"]["translations"][0]["translatedText"]
        latency_ms = (time.perf_counter() - started_at) * 1000
        return {
            "engine": "Google Translate",
            "translated_text": translated_text,
            "latency_ms": round(latency_ms, 2),
            "available": True,
            "error": None,
        }
    except requests.HTTPError as exc:
        # requests.HTTPError's default message embeds the full request URL,
        # which contains the API key as a query param — never surface that
        # to the API caller. Only the status code is safe to report.
        status_code = exc.response.status_code if exc.response is not None else "unknown"
        return {
            "engine": "Google Translate",
            "translated_text": None,
            "latency_ms": None,
            "available": False,
            "error": f"Google Translate API returned an error (HTTP {status_code}).",
        }
    except requests.RequestException:
        return {
            "engine": "Google Translate",
            "translated_text": None,
            "latency_ms": None,
            "available": False,
            "error": "Could not reach the Google Translate API.",
        }
    except (KeyError, IndexError, ValueError):
        return {
            "engine": "Google Translate",
            "translated_text": None,
            "latency_ms": None,
            "available": False,
            "error": "Google Translate API returned an unexpected response shape.",
        }


def run_translation_comparison(text: str, source_lang: str, target_lang: str) -> dict:
    return {
        "source_language": source_lang,
        "target_language": target_lang,
        "original_text": text,
        "results": [
            _run_indictrans2(text, source_lang, target_lang),
            _run_google_translate(text, source_lang, target_lang),
        ],
    }
