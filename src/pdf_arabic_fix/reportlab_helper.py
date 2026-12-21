"""ReportLab helpers: draw Arabic text and paragraphs without thinking about it.

ReportLab draws a string left to right, glyph by glyph, with no shaping and no
bidirectional reordering, and it does not apply the font's mark-positioning
tables. So:

* text is shaped and reordered first (:func:`pdf_arabic_fix.fix`),
* harakat are stripped by default, because ReportLab would draw each mark
  after its base letter instead of above it (``tashkeel="keep"`` if your text
  has none, or if you position marks yourself),
* paragraphs are wrapped in logical order and each line is reordered on its
  own, which is the order that keeps the last line of a paragraph last.

Usage::

    from reportlab.pdfgen import canvas
    from pdf_arabic_fix.reportlab_helper import draw_paragraph

    c = canvas.Canvas("out.pdf")
    draw_paragraph(c, "مرحبا بالعالم", 40, 780, 515, size=14)
    c.save()
"""

from __future__ import annotations

from typing import Optional

from .core import fix, wrap_to_width

DEFAULT_FONT = "Amiri"


def register_font(name: str = DEFAULT_FONT, path: Optional[str] = None) -> str:
    """Register the bundled Amiri (or a font at ``path``) with ReportLab."""
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont

    from .fonts import font_path

    if name not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(TTFont(name, str(path or font_path())))
    return name


def measure(
    text: str,
    font: str = DEFAULT_FONT,
    size: float = 12,
    *,
    tashkeel: str = "strip",
) -> float:
    """Width in points that ``text`` will occupy once shaped."""
    from reportlab.pdfbase import pdfmetrics

    register_font(font)
    return pdfmetrics.stringWidth(fix(text, tashkeel=tashkeel), font, size)


def draw_text(
    canvas,
    x: float,
    y: float,
    text: str,
    font: str = DEFAULT_FONT,
    size: float = 12,
    *,
    align: str = "right",
    tashkeel: str = "strip",
    color=None,
) -> float:
    """Draw one line of Arabic at ``(x, y)``. Returns the drawn width.

    ``align`` anchors the line at ``x``: ``"right"`` (default), ``"left"`` or
    ``"center"``.
    """
    from reportlab.pdfbase import pdfmetrics

    register_font(font)
    shaped = fix(text, tashkeel=tashkeel)
    width = pdfmetrics.stringWidth(shaped, font, size)
    if align == "right":
        x -= width
    elif align == "center":
        x -= width / 2
    elif align != "left":
        raise ValueError("align must be 'left', 'right' or 'center'")
    if color is not None:
        canvas.setFillColor(color)
    canvas.setFont(font, size)
    canvas.drawString(x, y, shaped)
    return width


def draw_paragraph(
    canvas,
    text: str,
    x: float,
    y: float,
    width: float,
    font: str = DEFAULT_FONT,
    size: float = 12,
    *,
    leading: Optional[float] = None,
    align: str = "right",
    tashkeel: str = "strip",
    color=None,
) -> float:
    """Wrap, shape and draw a paragraph. ``(x, y)`` is the top-left corner of
    the text box and ``width`` its usable width. Returns the height used."""
    register_font(font)
    leading = leading or size * 1.6
    lines = wrap_to_width(
        text,
        lambda candidate: measure(candidate, font, size, tashkeel=tashkeel),
        width,
    )
    for index, line in enumerate(lines):
        anchor = x + width if align == "right" else x + width / 2 if align == "center" else x
        draw_text(
            canvas,
            anchor,
            y - index * leading,
            line,
            font,
            size,
            align=align,
            tashkeel=tashkeel,
            color=color,
        )
    return len(lines) * leading
