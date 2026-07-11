"""Shared helper for writing an uploaded file to a size-capped temp path.

Used by any route that needs Whisper/EasyOCR to read a real file path rather
than an in-memory buffer.
"""

import tempfile
from pathlib import Path

from fastapi import HTTPException, UploadFile, status


async def save_upload_to_temp(upload: UploadFile, *, default_suffix: str, max_bytes: int, kind: str) -> Path:
    suffix = Path(upload.filename or f"file{default_suffix}").suffix or default_suffix
    data = await upload.read()
    if len(data) > max_bytes:
        max_mb = max_bytes // (1024 * 1024)
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"{kind} file too large (max {max_mb}MB).",
        )
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
        tmp.write(data)
        return Path(tmp.name)
