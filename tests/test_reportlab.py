import pytest

from pdf_arabic_fix.reportlab_helper import (
    DEFAULT_FONT,
    draw_paragraph,
    draw_text,
    measure,
    register_font,
)
from pdf_arabic_fix.fonts import bundled_fonts, font_path


def test_bundled_font_is_shipped():
    assert "Amiri-Regular.ttf" in bundled_fonts()
    assert font_path().is_file()


def test_register_font_returns_name():
    assert register_font() == DEFAULT_FONT
    assert register_font() == DEFAULT_FONT  # idempotent


def test_measure_is_positive():
    assert measure("سلام عليكم", size=12) > 0


def test_draw_text_and_paragraph_write_a_pdf(tmp_path):
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas

    target = tmp_path / "out.pdf"
    c = canvas.Canvas(str(target), pagesize=A4)
    width = draw_text(c, 500, 780, "مرحبا بالعالم", size=16)
    assert width > 0
    used = draw_paragraph(
        c,
        "نمت مبيعات المتجر بنسبة 27% خلال شهر ديسمبر 2026، وسجلت 1,240 طلبًا جديدًا.",
        40,
        700,
        400,
        size=12,
    )
    assert used > 0
    c.showPage()
    c.save()
    data = target.read_bytes()
    assert data[:4] == b"%PDF"
    assert len(data) > 2000


def test_paragraph_wraps_into_several_lines(tmp_path):
    from reportlab.pdfgen import canvas

    c = canvas.Canvas(str(tmp_path / "wrap.pdf"))
    long_text = " ".join(["كلمة"] * 80)
    used = draw_paragraph(c, long_text, 40, 700, 200, size=12)
    assert used >= 2 * 12 * 1.6


def test_unknown_align_is_rejected(tmp_path):
    from reportlab.pdfgen import canvas

    c = canvas.Canvas(str(tmp_path / "align.pdf"))
    with pytest.raises(ValueError):
        draw_text(c, 100, 100, "سلام", align="justify")
