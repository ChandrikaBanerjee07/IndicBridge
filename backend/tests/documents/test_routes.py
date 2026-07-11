import base64
import io

from fastapi.testclient import TestClient

from app.documents.exceptions import UnsupportedDocumentTypeError
from app.main import create_app


class FakeDocumentResult:
    def __init__(self):
        self.document_bytes = b"translated content"
        self.output_format = "txt"
        self.source_language = "en"
        self.target_language = "hi"
        self.paragraph_count = 2
        self.character_count = 20
        self.processing_time_ms = 42


def test_translate_document_endpoint_returns_base64_document(monkeypatch):
    monkeypatch.setattr(
        "app.api.v1.routes.documents.translate_document", lambda data, filename, src, tgt: FakeDocumentResult()
    )

    with TestClient(create_app()) as client:
        response = client.post(
            "/api/v1/documents/translate",
            files={"file": ("notes.txt", io.BytesIO(b"Hello\nWorld"), "text/plain")},
            data={"source_language": "en", "target_language": "hi"},
        )

    assert response.status_code == 200
    body = response.json()
    assert base64.b64decode(body["document_base64"]) == b"translated content"
    assert body["paragraph_count"] == 2


def test_translate_document_endpoint_maps_unsupported_type_to_400(monkeypatch):
    def _raise(*args, **kwargs):
        raise UnsupportedDocumentTypeError(".xyz")

    monkeypatch.setattr("app.api.v1.routes.documents.translate_document", _raise)

    with TestClient(create_app()) as client:
        response = client.post(
            "/api/v1/documents/translate",
            files={"file": ("notes.xyz", io.BytesIO(b"data"), "application/octet-stream")},
            data={"source_language": "en", "target_language": "hi"},
        )

    assert response.status_code == 400
