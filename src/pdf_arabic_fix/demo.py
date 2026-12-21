"""Build a one-page before/after PDF: the same Arabic text, raw and fixed.

The image at the top of the README is a render of this page.
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from .core import fix, wrap_to_width
from .reportlab_helper import DEFAULT_FONT, draw_paragraph, register_font

HEADING = "تقرير أداء المتجر — ديسمبر ٢٠٢٦"
BODY = (
    "نمت مبيعات المتجر بنسبة 27% خلال شهر ديسمبر 2026، وسجلت 1,240 طلبًا جديدًا "
    "من 18 محافظة. أعلى المحافظات كانت القاهرة ثم الجيزة ثم أسوان."
)
BULLETS = [
    "إجمالي الإيرادات: 486,300 جنيه",
    "متوسط قيمة الطلب: 392 جنيه",
    "نسبة الاسترجاع: 4.2% فقط",
    "أفضل منتج: شنطة لابتوب 15 بوصة",
]
MIXED = 'المنتج الأشهر: Laptop Sleeve 15" — نفد مرتين هذا الشهر.'
JOIN_DEMO = "لا، لن نغيّر الأسعار؛ الإصلاح يشمل كل التقارير."

INK = "#1a2233"
MUTED = "#5b6473"
BEFORE = "#b23b3b"
AFTER = "#1f7a4d"
PANEL = "#f4f5f7"


def _draw_raw_paragraph(canvas, text, x, y, width, font, size, leading):
    """Draw text the way a plain ReportLab call would: no shaping, no reorder."""
    from reportlab.pdfbase import pdfmetrics

    lines = wrap_to_width(text, lambda t: pdfmetrics.stringWidth(t, font, size), width)
    canvas.setFont(font, size)
    for index, line in enumerate(lines):
        canvas.drawString(x, y - index * leading, line)
    return len(lines) * leading


def build(
    output: str = "arabic-before-after.pdf",
    font: str = DEFAULT_FONT,
    font_file: Optional[str] = None,
) -> Path:
    """Write the demo PDF and return its path."""
    from reportlab.lib.colors import HexColor
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas as canvas_module

    register_font(font, font_file)
    path = Path(output)
    page_w, page_h = A4
    margin = 40.0
    inner_w = page_w - 2 * margin

    c = canvas_module.Canvas(str(path), pagesize=A4)
    c.setTitle("pdf-arabic-fix: before and after")

    # Title
    from reportlab.pdfbase import pdfmetrics

    c.setFillColor(HexColor(INK))
    c.setFont("Helvetica-Bold", 15)
    c.drawString(margin, page_h - 55, "pdf-arabic-fix")
    title_width = pdfmetrics.stringWidth("pdf-arabic-fix", "Helvetica-Bold", 15)
    c.setFont("Helvetica", 9.5)
    c.setFillColor(HexColor(MUTED))
    c.drawString(
        margin + title_width + 10,
        page_h - 55,
        "Arabic in PDFs: shaping + bidirectional order",
    )
    c.drawRightString(page_w - margin, page_h - 55, "github.com/abdobostawe97/pdf-arabic-fix")
    c.setStrokeColor(HexColor("#dfe3e8"))
    c.line(margin, page_h - 66, page_w - margin, page_h - 66)

    panel_top = page_h - 92
    panel_h = 258.0
    pad = 16.0
    text_w = inner_w - 2 * pad

    for index, (label, colour, fixed) in enumerate(
        (("Without pdf-arabic-fix  —  raw strings", BEFORE, False),
         ("With pdf-arabic-fix  —  fix() / draw_paragraph()", AFTER, True))
    ):
        top = panel_top - index * (panel_h + 18)
        bottom = top - panel_h
        c.setFillColor(HexColor(PANEL))
        c.setStrokeColor(HexColor(colour))
        c.setLineWidth(1)
        c.roundRect(margin, bottom, inner_w, panel_h, 6, stroke=1, fill=1)

        c.setFillColor(HexColor(colour))
        c.setFont("Helvetica-Bold", 10)
        c.drawString(margin + pad, top - 20, label)

        y = top - 48
        if fixed:
            c.setFillColor(HexColor(INK))
            draw_paragraph(c, HEADING, margin + pad, y, text_w, font, 17, leading=26)
            y -= 34
            c.setFillColor(HexColor(INK))
            height = draw_paragraph(c, BODY, margin + pad, y, text_w, font, 11, leading=19)
            y -= height + 8
            for bullet in BULLETS:
                draw_paragraph(c, "• " + bullet, margin + pad, y, text_w, font, 10.5, leading=17)
                y -= 17
            y -= 6
            c.setFillColor(HexColor(MUTED))
            draw_paragraph(c, MIXED, margin + pad, y, text_w, font, 10.5, leading=17)
            y -= 17
            draw_paragraph(c, JOIN_DEMO, margin + pad, y, text_w, font, 10.5, leading=17)
        else:
            c.setFillColor(HexColor(INK))
            _draw_raw_paragraph(c, HEADING, margin + pad, y, text_w, font, 17, 26)
            y -= 34
            height = _draw_raw_paragraph(c, BODY, margin + pad, y, text_w, font, 11, 19)
            y -= height + 8
            for bullet in BULLETS:
                _draw_raw_paragraph(c, "• " + bullet, margin + pad, y, text_w, font, 10.5, 17)
                y -= 17
            y -= 6
            c.setFillColor(HexColor(MUTED))
            _draw_raw_paragraph(c, MIXED, margin + pad, y, text_w, font, 10.5, 17)
            y -= 17
            _draw_raw_paragraph(c, JOIN_DEMO, margin + pad, y, text_w, font, 10.5, 17)

    c.setFillColor(HexColor(MUTED))
    c.setFont("Helvetica", 8.5)
    c.drawString(
        margin,
        panel_top - 2 * (panel_h + 18) - 6,
        "Same strings, same font, same layout code. Top: drawString(text). Bottom: draw_paragraph(text).",
    )
    c.showPage()
    c.save()
    return path


if __name__ == "__main__":  # pragma: no cover
    print(build())
