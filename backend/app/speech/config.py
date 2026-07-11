"""Configuration for the speech module (Whisper STT + Meta MMS-TTS).

Note on Coqui TTS: the spec called for Coqui TTS, but the `TTS` package
requires Python <3.12 and ships no Windows wheels at all (Linux-only +
a fragile sdist) — verified against PyPI metadata before writing this
module. It cannot install in this environment (Python 3.13, Windows).
Meta's MMS-TTS models are used instead: they load through the
`transformers` install we already have (same pattern as IndicTrans2),
need no extra fragile dependency, and cover all 11 supported languages.
"""

import logging
import os
import shutil
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

from app.infrastructure.config.settings import BACKEND_ROOT

logger = logging.getLogger(__name__)


def _ensure_ffmpeg_on_path() -> None:
    """Make sure `ffmpeg` is resolvable by subprocesses this process spawns.

    Whisper shells out to `ffmpeg` to decode arbitrary audio formats. Windows
    only broadcasts a PATH change to *new* processes whose parent re-reads the
    registry; a long-lived supervisor process (like the one that launches our
    dev server here) keeps its own cached environment and won't pick up a
    PATH update made by `winget install` after it started. If `ffmpeg` isn't
    already resolvable, search the standard winget install location and patch
    this process's PATH directly so subprocess calls we make can still find it.
    """
    if shutil.which("ffmpeg"):
        return

    local_app_data = os.environ.get("LOCALAPPDATA")
    if not local_app_data:
        return

    winget_packages = Path(local_app_data) / "Microsoft" / "WinGet" / "Packages"
    for candidate in winget_packages.glob("Gyan.FFmpeg*/**/bin/ffmpeg.exe"):
        bin_dir = str(candidate.parent)
        os.environ["PATH"] = bin_dir + os.pathsep + os.environ.get("PATH", "")
        logger.info("Patched PATH with ffmpeg location", extra={"ffmpeg_dir": bin_dir})
        return

    logger.warning("ffmpeg not found on PATH or in the standard winget install location")


_ensure_ffmpeg_on_path()

TTS_MODEL_REPOSITORIES: dict[str, str] = {
    "en": "facebook/mms-tts-eng",
    "hi": "facebook/mms-tts-hin",
    "ta": "facebook/mms-tts-tam",
    "te": "facebook/mms-tts-tel",
    "kn": "facebook/mms-tts-kan",
    "ml": "facebook/mms-tts-mal",
    "bn": "facebook/mms-tts-ben",
    "mr": "facebook/mms-tts-mar",
    "gu": "facebook/mms-tts-guj",
    "pa": "facebook/mms-tts-pan",
    "or": "facebook/mms-tts-ory",
}

WHISPER_CACHE_ROOT = BACKEND_ROOT / "models" / "whisper"
TTS_CACHE_ROOT = BACKEND_ROOT / "models" / "mms-tts"


def get_tts_cache_dir(language_code: str) -> Path:
    cache_dir = TTS_CACHE_ROOT / language_code
    cache_dir.mkdir(parents=True, exist_ok=True)
    return cache_dir


class SpeechSettings(BaseSettings):
    whisper_model_size: str = "base"  # tiny | base | small | medium | large
    max_audio_seconds: int = 120

    model_config = SettingsConfigDict(
        env_prefix="SPEECH_", env_file=BACKEND_ROOT / ".env", env_file_encoding="utf-8", extra="ignore"
    )


@lru_cache
def get_speech_settings() -> SpeechSettings:
    return SpeechSettings()
