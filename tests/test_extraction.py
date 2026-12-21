"""What a PDF extractor reads back out of a file this library generated.

The page looks right, but the bytes on it are Arabic Presentation Forms, so
whatever extracts the text sees those code points. These tests pin what
actually comes back instead of what one might expect, because the answer
depends on the extractor and on whether the line mixes directions.
"""

import unicodedata

import pytest

from pdf_arabic_fix.reportlab_helper import draw_paragraph

pytest.importorskip("pypdf")


def _build(tmp_path, text, name="round-trip.pdf"):
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas

    path = tmp_path / name
    c = canvas.Canvas(str(path), pagesize=A4)
    draw_paragraph(c, text, 40, 760, 400, size=14)
    c.showPage()
    c.save()
    return path


def _extract(path):
    from pypdf import PdfReader

    return PdfReader(str(path)).pages[0].extract_text()


def test_extraction_returns_presentation_forms(tmp_path):
    """A literal search for the logical string does not match the raw text."""
    text = "تقرير أداء المتجر"
    raw = _extract(_build(tmp_path, text))
    assert any(0xFE70 <= ord(ch) <= 0xFEFF for ch in raw)
    assert text not in raw


def test_pure_arabic_round_trips_after_nfkc(tmp_path):
    """pypdf hands the forms back in logical order, so NFKC restores the input."""
    text = "تقرير أداء المتجر"
    extracted = unicodedata.normalize("NFKC", _extract(_build(tmp_path, text))).strip()
    assert extracted == text


def test_lam_alef_is_one_character_until_nfkc(tmp_path):
    """The ligature is a single code point on the page: offsets shift by one."""
    text = "سلام"
    raw = _extract(_build(tmp_path, text)).strip()
    assert len(raw) == len(text) - 1
    assert unicodedata.normalize("NFKC", raw) == text


def test_mixed_number_keeps_its_characters_but_not_its_position(tmp_path):
    """Nothing is lost, but pypdf moves the LTR run to the front of the line."""
    text = "نمت المبيعات بنسبة 27%"
    extracted = unicodedata.normalize("NFKC", _extract(_build(tmp_path, text))).strip()
    assert "27" in extracted
    assert "نمت" in extracted
    assert extracted != text
    assert extracted.startswith(("%27", "27"))


def test_extraction_of_a_wrapped_paragraph_keeps_every_word(tmp_path):
    text = " ".join(["كلمة"] * 30)
    extracted = unicodedata.normalize("NFKC", _extract(_build(tmp_path, text)))
    assert extracted.count("كلمة") == 30
