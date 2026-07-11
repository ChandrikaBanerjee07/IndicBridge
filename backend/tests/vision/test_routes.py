import io

from fastapi.testclient import TestClient

from app.main import create_app
from app.vision.exceptions import NoTextDetectedError


class FakeImageTranslationResult:
    def __init__(self):
        self.extracted_text = "Hello there"
        self.source_language = "en"
        self.target_language = "hi"
        self.translated_text = "नमस्ते"
        self.ocr_confidence = 0.94
        self.processing_time_ms = 88


def test_supported_languages_endpoint_returns_list():
    with TestClient(create_app()) as client:
        response = client.get("/api/v1/vision/supported-languages")

    assert response.status_code == 200
    body = response.json()
    assert "en" in body
    assert "ml" not in body


def test_ocr_endpoint_returns_extracted_text(monkeypatch):
    monkeypatch.setattr(
        "app.api.v1.routes.vision.extract_text",
        lambda path, lang: ("Hello there", [("Hello there", 0.94)]),
    )

    with TestClient(create_app()) as client:
        response = client.post(
            "/api/v1/vision/ocr",
            files={"file": ("sign.png", io.BytesIO(b"fake-image-bytes"), "image/png")},
            data={"language": "en"},
        )

    assert response.status_code == 200
    body = response.json()
    assert body["full_text"] == "Hello there"
    assert body["blocks"][0]["confidence"] == 0.94


def test_ocr_endpoint_maps_no_text_detected_to_422(monkeypatch):
    def _raise(path, lang):
        raise NoTextDetectedError()

    monkeypatch.setattr("app.api.v1.routes.vision.extract_text", _raise)

    with TestClient(create_app()) as client:
        response = client.post(
            "/api/v1/vision/ocr",
            files={"file": ("blank.png", io.BytesIO(b"fake-image-bytes"), "image/png")},
            data={"language": "en"},
        )

    assert response.status_code == 422


def test_translate_image_endpoint_returns_translated_text(monkeypatch):
    monkeypatch.setattr(
        "app.api.v1.routes.vision.run_image_translation",
        lambda path, s, t: FakeImageTranslationResult(),
    )

    with TestClient(create_app()) as client:
        response = client.post(
            "/api/v1/vision/translate-image",
            files={"file": ("sign.png", io.BytesIO(b"fake-image-bytes"), "image/png")},
            data={"source_language": "en", "target_language": "hi"},
        )

    assert response.status_code == 200
    body = response.json()
    assert body["translated_text"] == "नमस्ते"
    assert body["ocr_confidence"] == 0.94
