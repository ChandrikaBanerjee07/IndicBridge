import numpy as np
import pytest

from app.speech.exceptions import UnsupportedTTSLanguageError
from app.speech.tts_service import TTSLoader, _waveform_to_wav_bytes


def test_tts_loader_is_a_singleton():
    assert TTSLoader() is TTSLoader()


def test_get_model_rejects_unsupported_language():
    with pytest.raises(UnsupportedTTSLanguageError):
        TTSLoader().get_model("xx")


def test_waveform_to_wav_bytes_produces_a_valid_riff_header():
    waveform = np.zeros(1600, dtype=np.float32)
    wav_bytes = _waveform_to_wav_bytes(waveform, sample_rate=16000)
    assert wav_bytes[:4] == b"RIFF"
    assert wav_bytes[8:12] == b"WAVE"


def test_waveform_to_wav_bytes_clips_out_of_range_values():
    waveform = np.array([2.0, -2.0, 0.0], dtype=np.float32)
    wav_bytes = _waveform_to_wav_bytes(waveform, sample_rate=16000)
    # Just verifying it doesn't raise on out-of-range float input and still
    # produces a well-formed WAV container.
    assert wav_bytes[:4] == b"RIFF"
