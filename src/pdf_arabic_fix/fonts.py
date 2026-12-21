"""Bundled font lookup.

Amiri (SIL Open Font License 1.1) ships with the package so the demo and the
tests work offline. It is a naskh face that contains the Arabic Presentation
Forms blocks, which is what shaping needs.
"""

from __future__ import annotations

from pathlib import Path

FONT_FILE = "Amiri-Regular.ttf"
FONT_LICENSE = "SIL Open Font License 1.1 (see fonts/LICENSE-AMIRI.txt)"


def font_path(name: str = FONT_FILE) -> Path:
    """Absolute path of a bundled font file."""
    path = Path(__file__).resolve().parent / "fonts" / name
    if not path.is_file():
        raise FileNotFoundError(f"bundled font not found: {path}")
    return path


def bundled_fonts() -> list:
    """Names of the font files shipped with the package."""
    directory = Path(__file__).resolve().parent / "fonts"
    return sorted(p.name for p in directory.glob("*.ttf"))
