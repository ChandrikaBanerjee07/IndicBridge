"""Custom exceptions for the vision (OCR) module."""


class VisionEngineError(Exception):
    """Base class for all vision-engine errors."""


class UnsupportedOCRLanguageError(VisionEngineError):
    def __init__(self, language_code: str):
        self.language_code = language_code
        super().__init__(
            f"OCR is not available for language '{language_code}' "
            "(EasyOCR has no recognition model for it)."
        )


class NoTextDetectedError(VisionEngineError):
    def __init__(self):
        super().__init__("No text could be detected in this image.")


class OCRModelLoadError(VisionEngineError):
    def __init__(self, language_code: str, reason: str):
        self.language_code = language_code
        super().__init__(f"Failed to load the OCR model for '{language_code}': {reason}")
