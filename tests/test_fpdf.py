import pytest

from pdf_arabic_fix.fpdf_helper import (
    DEFAULT_FAMILY,
    add_arabic_font,
    cell,
    fix_text,
    multi_cell,
    shaping_active,
)
from pdf_arabic_fix import fix


@pytest.fixture()
def pdf():
    fpdf = pytest.importorskip("fpdf")
    doc = fpdf.FPDF()
    add_arabic_font(doc)
    doc.add_page()
    return doc


def test_add_font_is_idempotent(pdf):
    assert add_arabic_font(pdf) == DEFAULT_FAMILY
    assert DEFAULT_FAMILY.lower() in {name.lower() for name in pdf.fonts}


def test_fix_text_shapes_when_fpdf_does_not(pdf):
    assert not shaping_active(pdf)
    assert fix_text("سلام", pdf=pdf) == fix("سلام", tashkeel="strip")


def test_fix_text_is_a_noop_when_fpdf_shapes(pdf):
    pdf.text_shaping = {"enabled": True}
    assert fix_text("سلام", pdf=pdf) == "سلام"


def test_multi_cell_puts_several_words_on_a_line(pdf):
    """w=0 means "to the right margin"; that must be the wrap width."""
    pdf.set_font(DEFAULT_FAMILY, size=12)
    before = pdf.get_y()
    multi_cell(pdf, 0, 8, " ".join(["كلمة"] * 40), align="R")
    lines = round((pdf.get_y() - before) / 8)
    assert 1 < lines < 40


def test_cell_and_multi_cell_write_a_pdf(pdf, tmp_path):
    pdf.set_font(DEFAULT_FAMILY, size=14)
    cell(pdf, 0, 10, "مرحبا بالعالم", align="R", new_x="LMARGIN", new_y="NEXT")
    multi_cell(
        pdf,
        0,
        8,
        "هذا نص طويل بما يكفي لكي يلتف على أكثر من سطر داخل الخلية، وفيه رقم 2026 وكلمة PDF.",
        align="R",
    )
    target = tmp_path / "out.pdf"
    pdf.output(str(target))
    data = target.read_bytes()
    assert data[:4] == b"%PDF"
    assert len(data) > 2000
