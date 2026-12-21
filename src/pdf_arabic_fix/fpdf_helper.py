"""fpdf2 helpers.

fpdf2 shapes Arabic itself when ``uharfbuzz`` is installed. When it is not,
fpdf2 draws the text as given, so Arabic comes out disconnected and in the
wrong order. These helpers shape only when fpdf2 is not already shaping, so
they are safe either way.
"""

from __future__ import annotations

from typing import Optional

from .core import fix, wrap_to_width

DEFAULT_FAMILY = "Amiri"


def add_arabic_font(
    pdf,
    family: str = DEFAULT_FAMILY,
    path: Optional[str] = None,
    style: str = "",
    **kwargs,
) -> str:
    """Add the bundled Amiri (or a font at ``path``) to an ``FPDF`` instance."""
    from .fonts import font_path

    known = {name.lower() for name in getattr(pdf, "fonts", {})}
    if family.lower() not in known:
        pdf.add_font(family, style, str(path or font_path()), **kwargs)
    return family


def shaping_active(pdf) -> bool:
    """True when fpdf2 will shape and reorder Arabic on its own."""
    return bool(getattr(pdf, "text_shaping", None))


def fix_text(text: str, *, pdf=None, tashkeel: str = "strip") -> str:
    """Shape and reorder ``text`` unless ``pdf`` already does it."""
    if pdf is not None and shaping_active(pdf):
        return text
    return fix(text, tashkeel=tashkeel)


def cell(
    pdf,
    w: float,
    h: Optional[float] = None,
    text: str = "",
    *,
    align: str = "R",
    tashkeel: str = "strip",
    **kwargs,
):
    """``pdf.cell`` with Arabic text shaped."""
    return pdf.cell(w, h, text=fix_text(text, pdf=pdf, tashkeel=tashkeel), align=align, **kwargs)


def multi_cell(
    pdf,
    w: float,
    h: Optional[float] = None,
    text: str = "",
    *,
    align: str = "R",
    tashkeel: str = "strip",
    **kwargs,
):
    """``pdf.multi_cell`` with the line wrapping done in logical order.

    fpdf2 wraps the string it is given; given an already-reordered string it
    wraps in the wrong place. This wraps first, then reorders each line.
    """
    if shaping_active(pdf):
        return pdf.multi_cell(w, h, text=text, align=align, **kwargs)
    # fpdf2 treats w=0 as "up to the right margin"
    usable = w if w else pdf.w - pdf.r_margin - pdf.x
    inner = usable - 2 * getattr(pdf, "c_margin", 1)
    lines = wrap_to_width(
        text,
        lambda candidate: pdf.get_string_width(fix(candidate, tashkeel=tashkeel)),
        inner,
    )
    kwargs.setdefault("new_x", "LMARGIN")
    kwargs.setdefault("new_y", "NEXT")
    for line in lines:
        pdf.multi_cell(w, h, text=fix(line, tashkeel=tashkeel), align=align, **kwargs)
