import pytest

from app.translation.detector import detect_language
from app.translation.exceptions import EmptyTextError

SAMPLES = [
    ("English", "en", "This is a simple sentence written in English."),
    ("Hindi", "hi", "यह एक सरल वाक्य है जो हिंदी में लिखा गया है।"),
    ("Tamil", "ta", "இது தமிழில் எழுதப்பட்ட ஒரு எளிய வாக்கியம்."),
    ("Bengali", "bn", "এটি বাংলায় লেখা একটি সহজ বাক্য।"),
]


@pytest.mark.parametrize("label,expected_code,text", SAMPLES)
def test_detect_language_identifies_expected_language(label, expected_code, text):
    detected_code, confidence = detect_language(text)
    assert detected_code == expected_code, f"expected {label} ({expected_code}), got {detected_code}"
    assert 0.0 <= confidence <= 1.0


def test_detect_language_rejects_empty_text():
    with pytest.raises(EmptyTextError):
        detect_language("   ")
