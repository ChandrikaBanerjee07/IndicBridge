import pytest

from app.vision.exceptions import NoTextDetectedError, UnsupportedOCRLanguageError
from app.vision.ocr_service import OCRLoader, extract_text


def test_ocr_loader_is_a_singleton():
    assert OCRLoader() is OCRLoader()


def test_get_reader_rejects_unsupported_language():
    with pytest.raises(UnsupportedOCRLanguageError):
        OCRLoader().get_reader("ml")  # Malayalam has no EasyOCR recognition model


def test_extract_text_raises_when_no_blocks_found(monkeypatch):
    class FakeReader:
        def readtext(self, path):
            return []

    monkeypatch.setattr("app.vision.ocr_service.get_ocr_loader", lambda: _FakeLoader(FakeReader()))

    with pytest.raises(NoTextDetectedError):
        extract_text("fake.png", "en")


def test_extract_text_joins_blocks_and_reports_confidence(monkeypatch):
    class FakeReader:
        def readtext(self, path):
            return [
                ([], "Good", 0.9),
                ([], "morning", 0.8),
            ]

    monkeypatch.setattr("app.vision.ocr_service.get_ocr_loader", lambda: _FakeLoader(FakeReader()))

    full_text, blocks = extract_text("fake.png", "en")
    assert full_text == "Good morning"
    assert blocks == [("Good", 0.9), ("morning", 0.8)]


class _FakeLoader:
    def __init__(self, reader):
        self._reader = reader

    def get_reader(self, language_code):
        return self._reader
