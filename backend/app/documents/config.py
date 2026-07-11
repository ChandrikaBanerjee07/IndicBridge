"""Configuration for the document translation module.

Formatting-preservation honesty note:
- DOCX: paragraph-level formatting (style, alignment, the first run's
  font/bold/size) is preserved — translated text replaces the first run and
  any additional runs in that paragraph are cleared. Mixed formatting
  *within* a single paragraph (e.g. one bold word in a sentence) cannot
  survive translation, since word boundaries change.
- PDF: true layout-preserving PDF editing (keeping exact glyph positions)
  is out of scope for a reasonable-effort implementation. Text is extracted
  page by page, translated, and re-typeset into a clean new PDF — page
  breaks are preserved, exact original layout/fonts are not.
- TXT: trivial, no formatting to preserve.
"""

import logging
import platform
from pathlib import Path

logger = logging.getLogger(__name__)

SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt"}

MAX_DOCUMENT_CHARS = 50_000  # across the whole document, before it's rejected as too large

# Windows ships "Nirmala UI", a single TTF collection covering Devanagari,
# Tamil, Telugu, Kannada, Malayalam, Bengali, Gujarati, Gurmukhi, and Oriya —
# exactly the scripts IndicBridge needs — so translated PDFs render correctly
# instead of showing blank boxes (reportlab's built-in fonts are Latin-only).
_NIRMALA_PATH = Path("C:/Windows/Fonts/Nirmala.ttc")

# On Linux (including the shipped Docker image), the equivalent coverage
# comes from the "Noto Sans" family, installed via `apt-get install
# fonts-noto-core` in backend/Dockerfile. Checked in priority order; the
# first candidate that exists on disk wins.
_LINUX_FONT_CANDIDATES = [
    Path("/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf"),
    Path("/usr/share/fonts/noto/NotoSansDevanagari-Regular.ttf"),
    Path("/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"),
]

_warned_missing_font = False


def get_indic_font_path() -> Path | None:
    global _warned_missing_font

    if platform.system() == "Windows" and _NIRMALA_PATH.exists():
        return _NIRMALA_PATH

    for candidate in _LINUX_FONT_CANDIDATES:
        if candidate.exists():
            return candidate

    if not _warned_missing_font:
        logger.warning(
            "No Indic-script font found (checked Windows Nirmala.ttc and Linux Noto Sans paths) — "
            "PDF document translation will fall back to Helvetica and Indic-script text will render "
            "as blank boxes. Install 'fonts-noto-core' (Linux) or run on Windows to fix this."
        )
        _warned_missing_font = True

    return None
