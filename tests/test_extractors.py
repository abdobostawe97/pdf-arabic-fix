"""One test per extractor: what each one hands back for the same PDF.

Extractors disagree, and the disagreement is what breaks search and indexing
downstream, so each behaviour is pinned here separately. If a release flips
one of them, that test goes red instead of the change going unnoticed.

The three axes: logical vs visual order, presentation forms vs base letters,
and whether bidi control characters are added.
"""

import shutil
import subprocess
import unicodedata

import pytest

from pdf_arabic_fix import fix
from pdf_arabic_fix.reportlab_helper import draw_paragraph

TEXT = "تقرير أداء المتجر"
DRAWN = fix(TEXT, tashkeel="strip")  # the string actually drawn: visual order


def _has_presentation_forms(text):
    return any(0xFE70 <= ord(ch) <= 0xFEFF for ch in text)


@pytest.fixture(scope="module")
def pdf(tmp_path_factory):
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas

    path = tmp_path_factory.mktemp("extractors") / "pinned.pdf"
    c = canvas.Canvas(str(path), pagesize=A4)
    draw_paragraph(c, TEXT, 40, 760, 400, size=14)
    c.showPage()
    c.save()
    return path


def test_pypdf_logical_order_presentation_forms(pdf):
    """pypdf reorders to logical order and keeps the presentation forms."""
    pypdf = pytest.importorskip("pypdf")

    raw = pypdf.PdfReader(str(pdf)).pages[0].extract_text()
    assert _has_presentation_forms(raw)
    assert raw.strip() != TEXT
    assert unicodedata.normalize("NFKC", raw).strip() == TEXT


def test_pdfminer_visual_order_presentation_forms(pdf):
    """pdfminer.six returns the drawn string as-is: visual order."""
    pytest.importorskip("pdfminer")
    from pdfminer.high_level import extract_text

    raw = extract_text(str(pdf))
    assert _has_presentation_forms(raw)
    assert raw.strip() == DRAWN
    assert unicodedata.normalize("NFKC", raw).strip() != TEXT


def test_pdfplumber_matches_pdfminer(pdf):
    """pdfplumber sits on pdfminer, so it returns visual order too."""
    pytest.importorskip("pdfplumber")
    import pdfplumber

    with pdfplumber.open(str(pdf)) as document:
        raw = document.pages[0].extract_text()
    assert _has_presentation_forms(raw)
    assert raw.strip() == DRAWN
    assert unicodedata.normalize("NFKC", raw).strip() != TEXT


def test_pdftotext_logical_order_with_bidi_controls(pdf):
    """poppler keeps logical order but wraps the run in U+202B ... U+202C."""
    if shutil.which("pdftotext") is None:
        pytest.skip("pdftotext (poppler) is not installed")

    raw = subprocess.run(
        ["pdftotext", "-q", str(pdf), "-"], capture_output=True, text=True, check=True
    ).stdout
    assert "\u202b" in raw and "\u202c" in raw
    assert _has_presentation_forms(raw)
    # the controls are not whitespace, so strip() alone does not remove them
    cleaned = unicodedata.normalize("NFKC", raw).strip().strip("\u202b\u202c")
    assert cleaned == TEXT
    assert raw.strip() != TEXT  # the control characters are why


def test_pypdfium2_base_letters_logical_order(pdf):
    """PDFium normalises to base letters and returns logical order."""
    pdfium = pytest.importorskip("pypdfium2")

    raw = pdfium.PdfDocument(str(pdf))[0].get_textpage().get_text_range()
    assert not _has_presentation_forms(raw)
    assert raw.strip() == TEXT
