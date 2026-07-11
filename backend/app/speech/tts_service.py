"""Meta MMS-TTS: lazy per-language singleton loader + speech synthesis.

See config.py for why MMS-TTS is used instead of the originally-specified
Coqui TTS (which cannot install on Python 3.13 / Windows).
"""

import io
import logging
import threading
import time
import wave

import numpy as np
import torch
from transformers import AutoTokenizer, VitsModel

from app.speech.config import TTS_MODEL_REPOSITORIES, get_tts_cache_dir
from app.speech.exceptions import NoSynthesizableTextError, TTSModelLoadError, UnsupportedTTSLanguageError

logger = logging.getLogger(__name__)


class LoadedTTSModel:
    __slots__ = ("model", "tokenizer", "sample_rate")

    def __init__(self, model, tokenizer, sample_rate: int):
        self.model = model
        self.tokenizer = tokenizer
        self.sample_rate = sample_rate


class TTSLoader:
    """Thread-safe singleton that lazily loads one MMS-TTS model per language."""

    _instance: "TTSLoader | None" = None
    _instance_lock = threading.Lock()

    def __new__(cls) -> "TTSLoader":
        with cls._instance_lock:
            if cls._instance is None:
                instance = super().__new__(cls)
                instance._models = {}
                instance._load_locks = {}
                instance._locks_guard = threading.Lock()
                cls._instance = instance
            return cls._instance

    def _get_load_lock(self, language_code: str) -> threading.Lock:
        with self._locks_guard:
            if language_code not in self._load_locks:
                self._load_locks[language_code] = threading.Lock()
            return self._load_locks[language_code]

    def get_model(self, language_code: str) -> LoadedTTSModel:
        if language_code not in TTS_MODEL_REPOSITORIES:
            raise UnsupportedTTSLanguageError(language_code)

        if language_code in self._models:
            return self._models[language_code]

        with self._get_load_lock(language_code):
            if language_code in self._models:
                return self._models[language_code]

            repo_id = TTS_MODEL_REPOSITORIES[language_code]
            cache_dir = get_tts_cache_dir(language_code)

            logger.info("Loading MMS-TTS model", extra={"repo_id": repo_id, "language": language_code})
            started_at = time.perf_counter()
            try:
                tokenizer = AutoTokenizer.from_pretrained(repo_id, cache_dir=str(cache_dir))
                model = VitsModel.from_pretrained(repo_id, cache_dir=str(cache_dir))
                model.eval()
            except Exception as exc:
                logger.exception("Failed to load MMS-TTS model", extra={"language": language_code})
                raise TTSModelLoadError(language_code=language_code, reason=str(exc)) from exc

            load_time_ms = round((time.perf_counter() - started_at) * 1000)
            loaded = LoadedTTSModel(model=model, tokenizer=tokenizer, sample_rate=model.config.sampling_rate)
            self._models[language_code] = loaded
            logger.info("MMS-TTS model loaded", extra={"language": language_code, "load_time_ms": load_time_ms})
            return loaded

    def is_loaded(self, language_code: str) -> bool:
        return language_code in self._models


def get_tts_loader() -> TTSLoader:
    return TTSLoader()


def _waveform_to_wav_bytes(waveform: np.ndarray, sample_rate: int) -> bytes:
    pcm16 = (waveform * 32767).clip(-32768, 32767).astype(np.int16)
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(sample_rate)
        handle.writeframes(pcm16.tobytes())
    return buffer.getvalue()


def synthesize_speech(text: str, language_code: str) -> tuple[bytes, int]:
    """Synthesize speech for `text` in `language_code`. Returns (wav_bytes, sample_rate)."""
    loaded = get_tts_loader().get_model(language_code)

    inputs = loaded.tokenizer(text, return_tensors="pt")
    if inputs["input_ids"].numel() == 0:
        # The tokenizer recognized none of the characters in `text` for this
        # language's script/vocabulary, producing an empty (and wrongly
        # float-typed) tensor that would otherwise crash the model's
        # embedding layer with a cryptic dtype error.
        raise NoSynthesizableTextError(language_code)

    with torch.no_grad():
        output = loaded.model(**inputs).waveform

    waveform = output.squeeze().cpu().numpy()
    wav_bytes = _waveform_to_wav_bytes(waveform, loaded.sample_rate)
    return wav_bytes, loaded.sample_rate
