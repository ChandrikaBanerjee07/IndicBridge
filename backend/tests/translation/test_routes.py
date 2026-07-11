"""API-level tests for the translation endpoints.

The heavy TranslationService (which would otherwise download/run IndicTrans2)
is swapped out via FastAPI's dependency_overrides for a lightweight fake, so
these tests verify request/response wiring and error-mapping, not model
quality — model correctness is verified separately via a live run.
"""

from fastapi.testclient import TestClient

from app.api.v1.dependencies import get_translation_service
from app.main import create_app
from app.translation.exceptions import ModelLoadError, UnsupportedLanguageError
from app.translation.translator import BatchTranslationResult, TranslationResult


class FakeTranslationService:
    def __init__(self, translate_result=None, batch_result=None, raise_error=None):
        self._translate_result = translate_result
        self._batch_result = batch_result
        self._raise_error = raise_error

    def translate(self, text, source_lang, target_lang):
        if self._raise_error:
            raise self._raise_error
        return self._translate_result

    def translate_batch(self, texts, source_lang, target_lang):
        if self._raise_error:
            raise self._raise_error
        return self._batch_result


def make_client(fake_service):
    app = create_app()
    app.dependency_overrides[get_translation_service] = lambda: fake_service
    return TestClient(app)


def test_detect_language_returns_hindi_for_hindi_text():
    with make_client(FakeTranslationService()) as client:
        response = client.post("/api/v1/detect-language", json={"text": "यह एक परीक्षण वाक्य है।"})
        assert response.status_code == 200
        body = response.json()
        assert body["detected_language"] == "hi"
        assert 0.0 <= body["confidence"] <= 1.0


def test_detect_language_rejects_empty_text():
    with make_client(FakeTranslationService()) as client:
        response = client.post("/api/v1/detect-language", json={"text": ""})
        assert response.status_code == 422  # pydantic min_length=1 on the request body


def test_translate_returns_expected_shape():
    fake_result = TranslationResult(
        "நீங்கள் எப்படி இருக்கிறீர்கள்?",
        0.42,
        "IndicTrans2",
        cached=False,
        source_language="bn",
        direction_label="Indic → Indic",
    )
    with make_client(FakeTranslationService(translate_result=fake_result)) as client:
        response = client.post(
            "/api/v1/translate",
            json={"source_language": "bn", "target_language": "ta", "text": "তুমি কেমন আছো?"},
        )
        assert response.status_code == 200
        body = response.json()
        assert body["success"] is True
        assert body["original_text"] == "তুমি কেমন আছো?"
        assert body["translated_text"] == "நீங்கள் எப்படி இருக்கிறீர்கள்?"
        assert body["source_language"] == "bn"
        assert body["target_language"] == "ta"
        assert body["model"] == "IndicTrans2"
        assert body["translation_direction"] == "Indic → Indic"
        assert body["processing_time_ms"] == 420
        assert body["cache_hit"] is False
        assert "timestamp" in body


def test_translate_maps_unsupported_language_to_400():
    with make_client(FakeTranslationService(raise_error=UnsupportedLanguageError("xx"))) as client:
        response = client.post(
            "/api/v1/translate",
            json={"source_language": "xx", "target_language": "hi", "text": "hello"},
        )
        assert response.status_code == 400


def test_translate_maps_model_load_error_to_503():
    with make_client(FakeTranslationService(raise_error=ModelLoadError("en-indic", "network timeout"))) as client:
        response = client.post(
            "/api/v1/translate",
            json={"source_language": "en", "target_language": "hi", "text": "hello"},
        )
        assert response.status_code == 503


def test_translate_rejects_empty_text_body():
    with make_client(FakeTranslationService()) as client:
        response = client.post(
            "/api/v1/translate",
            json={"source_language": "en", "target_language": "hi", "text": ""},
        )
        assert response.status_code == 422


def test_translate_batch_returns_expected_shape():
    fake_result = BatchTranslationResult(
        ["ஒன்று", "இரண்டு"], 0.8, "IndicTrans2", source_language="en", direction_label="English → Indic"
    )
    with make_client(FakeTranslationService(batch_result=fake_result)) as client:
        response = client.post(
            "/api/v1/translate/batch",
            json={"source_language": "en", "target_language": "ta", "texts": ["one", "two"]},
        )
        assert response.status_code == 200
        body = response.json()
        assert body["translations"] == ["ஒன்று", "இரண்டு"]
        assert body["original_texts"] == ["one", "two"]
        assert body["translation_direction"] == "English → Indic"
        assert body["processing_time_ms"] == 800


class FakeModelLoader:
    def __init__(self, loaded_directions=frozenset()):
        self._loaded = set(loaded_directions)

    def is_loaded(self, direction):
        return direction in self._loaded

    def get(self, direction):
        self._loaded.add(direction)
        return object()


def test_warmup_loads_only_missing_models(monkeypatch):
    from app.translation.config import ModelDirection

    fake_loader = FakeModelLoader(loaded_directions={ModelDirection.EN_INDIC})
    monkeypatch.setattr("app.api.v1.routes.translation.get_model_loader", lambda: fake_loader)

    with make_client(FakeTranslationService()) as client:
        response = client.post("/api/v1/warmup")
        assert response.status_code == 200
        body = response.json()
        assert body["success"] is True
        assert set(body["already_loaded"]) == {"en-indic"}
        assert set(body["newly_loaded"]) == {"indic-en", "indic-indic"}
        assert set(body["directions_loaded"]) == {"en-indic", "indic-en", "indic-indic"}
