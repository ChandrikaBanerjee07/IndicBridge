"""Custom exceptions for the speech module."""


class SpeechEngineError(Exception):
    """Base class for all speech-engine errors."""


class UnsupportedAudioFormatError(SpeechEngineError):
    def __init__(self, filename: str):
        self.filename = filename
        super().__init__(f"Could not decode audio file '{filename}'. Try WAV, MP3, M4A, or OGG.")


class AudioTooLongError(SpeechEngineError):
    def __init__(self, duration_seconds: float, max_seconds: int):
        self.duration_seconds = duration_seconds
        self.max_seconds = max_seconds
        super().__init__(
            f"Audio is {duration_seconds:.1f}s long, exceeding the maximum of {max_seconds}s."
        )


class UnsupportedTTSLanguageError(SpeechEngineError):
    def __init__(self, language_code: str):
        self.language_code = language_code
        super().__init__(f"No text-to-speech voice is available for language '{language_code}'.")


class NoSynthesizableTextError(SpeechEngineError):
    def __init__(self, language_code: str):
        self.language_code = language_code
        super().__init__(
            f"None of the characters in this text can be synthesized in language '{language_code}' "
            "— check that the text is written in that language's script."
        )


class STTModelLoadError(SpeechEngineError):
    def __init__(self, reason: str):
        super().__init__(f"Failed to load the speech-to-text model: {reason}")


class TTSModelLoadError(SpeechEngineError):
    def __init__(self, language_code: str, reason: str):
        self.language_code = language_code
        super().__init__(f"Failed to load the text-to-speech model for '{language_code}': {reason}")
