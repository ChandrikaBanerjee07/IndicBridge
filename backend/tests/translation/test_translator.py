"""Unit tests for TranslationService.

Model inference (app.translation.inference.run_inference/run_batch_inference)
is monkeypatched here so these tests exercise validation, caching, and
identity-translation behavior without downloading or running IndicTrans2.
"""

import pytest

from app.translation.cache import TranslationCache
from app.translation.exceptions import EmptyTextError, TextTooLongError, UnsupportedLanguageError
from app.translation.translator import TranslationService


@pytest.fixture
def service():
    return TranslationService(cache=TranslationCache(max_size=10))


def test_validate_languages_rejects_unsupported_source(service):
    with pytest.raises(UnsupportedLanguageError):
        service.validate_languages("xx", "hi")


def test_validate_languages_rejects_unsupported_target(service):
    with pytest.raises(UnsupportedLanguageError):
        service.validate_languages("en", "xx")


def test_translate_same_language_is_a_no_op(service):
    result = service.translate("hello there", "en", "en")
    assert result.translated_text == "hello there"
    assert result.model_name == "identity"
    assert result.cached is False


def test_translate_rejects_empty_text(service):
    with pytest.raises(EmptyTextError):
        service.translate("   ", "en", "hi")


def test_translate_rejects_text_over_max_length(service):
    long_text = "a" * (service._max_text_length + 1)
    with pytest.raises(TextTooLongError):
        service.translate(long_text, "en", "hi")


def test_translate_invokes_inference_and_caches_result(service, monkeypatch):
    calls = []

    def fake_run_inference(text, source_lang, target_lang, direction):
        calls.append((text, source_lang, target_lang, direction))
        return "translated-once"

    monkeypatch.setattr("app.translation.translator.run_inference", fake_run_inference)

    first = service.translate("hello", "en", "hi")
    assert first.translated_text == "translated-once"
    assert first.cached is False
    assert len(calls) == 1

    second = service.translate("hello", "en", "hi")
    assert second.translated_text == "translated-once"
    assert second.cached is True
    assert len(calls) == 1  # inference must not run again for a cached request


def test_translate_batch_invokes_batch_inference(service, monkeypatch):
    def fake_run_batch_inference(texts, source_lang, target_lang, direction):
        return [f"translated-{text}" for text in texts]

    monkeypatch.setattr("app.translation.translator.run_batch_inference", fake_run_batch_inference)

    result = service.translate_batch(["one", "two"], "en", "ta")
    assert result.translated_texts == ["translated-one", "translated-two"]
    assert result.model_name == "IndicTrans2"


def test_translate_batch_chunks_long_items(service, monkeypatch):
    calls = []

    def fake_run_batch_inference(texts, source_lang, target_lang, direction):
        calls.append(list(texts))
        return [f"[{t}]" for t in texts]

    monkeypatch.setattr("app.translation.translator.run_batch_inference", fake_run_batch_inference)
    service._chunk_max_chars = 20

    short = "Short item."
    long_item = "This is one. This is two. This is three."
    result = service.translate_batch([short, long_item], "en", "hi")

    assert len(calls) == 1
    flattened = calls[0]
    assert flattened[0] == short  # short item passed through as a single chunk
    assert len(flattened) > 2  # long item was split into multiple chunks

    assert result.translated_texts[0] == f"[{short}]"
    assert result.translated_texts[1].startswith("[")  # rejoined chunks for the long item


def test_translate_resolves_auto_source_language(service, monkeypatch):
    monkeypatch.setattr("app.translation.translator.detect_language", lambda text: ("hi", 0.99))
    monkeypatch.setattr("app.translation.translator.run_inference", lambda text, s, t, d: "translated")

    result = service.translate("नमस्ते", "auto", "en")
    assert result.source_language == "hi"
    assert result.detected_language == "hi"
    assert result.translated_text == "translated"


def test_translate_chunks_long_text(service, monkeypatch):
    calls = []

    def fake_run_batch_inference(texts, source_lang, target_lang, direction):
        calls.append(texts)
        return [f"[{t}]" for t in texts]

    monkeypatch.setattr("app.translation.translator.run_batch_inference", fake_run_batch_inference)
    service._chunk_max_chars = 20

    long_text = "This is one. This is two. This is three."
    result = service.translate(long_text, "en", "hi")

    assert len(calls) == 1
    assert len(calls[0]) > 1  # split into multiple chunks
    assert result.translated_text.startswith("[")
