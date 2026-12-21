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


def test_mixed_number_line_extracts_with_the_number_at_the_front(tmp_path):
    """Pinned as it is today: pypdf moves the LTR run to the front of the line.

    If a future change fixes this, this test fails on purpose, so the change is
    a decision rather than a surprise.
    """
    text = "نمت المبيعات بنسبة 27%"
    extracted = unicodedata.normalize("NFKC", _extract(_build(tmp_path, text))).strip()
    assert extracted == "%27 نمت المبيعات بنسبة"
    assert extracted != text


def test_extraction_of_a_wrapped_paragraph_keeps_every_word(tmp_path):
    text = " ".join(["كلمة"] * 30)
    extracted = unicodedata.normalize("NFKC", _extract(_build(tmp_path, text)))
    assert extracted.count("كلمة") == 30

def test_persian_letters_round_trip(tmp_path):
    """گ and چ go through the same path as Arabic letters."""
    text = "گچ"
    raw = _extract(_build(tmp_path, text)).strip()
    assert "\uFB94" in raw  # gaf initial form
    assert "\uFB7B" in raw  # cheh final form
    assert unicodedata.normalize("NFKC", raw) == text


def test_zwnj_prevents_the_join_but_is_lost_on_extraction(tmp_path):
    """The ZWNJ never reaches the page, so the extracted text loses it."""
    text = "می\u200cز"
    raw = _extract(_build(tmp_path, text)).strip()
    assert "\u200c" not in raw
    assert "\uFBFD" in raw      # farsi yeh isolated: the join was prevented
    assert "\uFBFF" not in raw  # medial would mean the ZWNJ was ignored
    nfkc = unicodedata.normalize("NFKC", raw)
    assert "\u200c" not in nfkc
    assert nfkc == text.replace("\u200c", "")  # the character itself is gone
    assert nfkc != text                          # so the round trip is not exact
