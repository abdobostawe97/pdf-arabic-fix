# pdf-arabic-fix

**Arabic that actually renders in generated PDFs.** Letter joining, lam-alef ligatures, harakat handling and right-to-left ordering, with one-call helpers for ReportLab and fpdf2.

![Before and after: the same Arabic strings drawn with a plain ReportLab call and with pdf-arabic-fix](docs/before-after.png)

[![CI](https://github.com/abdobostawe97/pdf-arabic-fix/actions/workflows/ci.yml/badge.svg)](https://github.com/abdobostawe97/pdf-arabic-fix/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/pdf-arabic-fix.svg)](https://pypi.org/project/pdf-arabic-fix/)
[![Python](https://img.shields.io/pypi/pyversions/pdf-arabic-fix.svg)](https://pypi.org/project/pdf-arabic-fix/)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

## The problem

ReportLab and fpdf2 (without `uharfbuzz`) draw a string glyph by glyph, left to
right, exactly as the characters appear in the string. Arabic needs the
opposite on both counts, so this is what you get:

```python
from reportlab.pdfgen import canvas

c = canvas.Canvas("report.pdf")
c.setFont("Amiri", 14)
c.drawString(40, 780, "تقرير أداء المتجر — ديسمبر ٢٠٢٦")   # disconnected, backwards
c.save()
```

Every letter comes out in its isolated form, running the wrong way, and
lam+alef never becomes ﻻ. The usual fix is to install `arabic-reshaper` and
`python-bidi` and remember to call both, in the right order, on every string,
and to wrap paragraphs before reordering them rather than after. This package
is that, packaged properly, with the font handling and the wrapping done for
you.

## Install

```bash
pip install pdf-arabic-fix                 # core (shaping + reordering)
pip install "pdf-arabic-fix[reportlab]"    # + ReportLab helpers
pip install "pdf-arabic-fix[fpdf2]"        # + fpdf2 helpers
pip install "pdf-arabic-fix[all]"          # both
```

Python 3.9+. The only runtime dependency is `python-bidi`. A copy of the
[Amiri](https://github.com/aliftype/amiri) font (SIL OFL 1.1) ships with the
package so the demo and the tests work offline.

## ReportLab

```python
from reportlab.pdfgen import canvas
from pdf_arabic_fix.reportlab_helper import draw_paragraph, draw_text, register_font

register_font()                       # bundled Amiri, or register_font("Cairo", "/path/Cairo.ttf")

c = canvas.Canvas("report.pdf")
draw_text(c, 555, 780, "تقرير أداء المتجر — ديسمبر ٢٠٢٦", size=18)   # right-aligned
draw_paragraph(
    c,
    "نمت مبيعات المتجر بنسبة 27% خلال شهر ديسمبر 2026، وسجلت 1,240 طلبًا جديدًا.",
    40, 740, 515,                     # x, y (top of the box), width
    size=12,
)
c.showPage()
c.save()
```

`draw_text` returns the width it drew; `draw_paragraph` returns the height it
used, so you can stack blocks. Both take `align="right" | "left" | "center"`.

## fpdf2

```python
from fpdf import FPDF
from pdf_arabic_fix.fpdf_helper import add_arabic_font, cell, multi_cell

pdf = FPDF()
add_arabic_font(pdf)
pdf.add_page()
pdf.set_font("Amiri", size=14)
cell(pdf, 0, 10, "مرحبا بالعالم", align="R", new_x="LMARGIN", new_y="NEXT")
multi_cell(pdf, 0, 8, "نص طويل يلتف على أكثر من سطر، وفيه رقم 2026 وكلمة PDF.", align="R")
pdf.output("report.pdf")
```

If `uharfbuzz` is installed, fpdf2 already shapes Arabic correctly, and the
helpers step out of the way (they check `pdf.text_shaping` and pass the text
through untouched). Wrapping is still done in logical order, because fpdf2
wraps the string it is given and a reordered string wraps in the wrong place.

## Any other PDF writer

```python
from pdf_arabic_fix import fix

fix("تقرير أداء المتجر")      # -> visual-order string, draw it with any LTR text call
fix("سلام", tashkeel="strip") # drop harakat
fix("سلام", ligatures=False)  # no lam-alef / Allah ligatures
```

## Command line

```bash
pdf-arabic-fix text "تقرير أداء المتجر"        # print the fixed string
pdf-arabic-fix file report.txt -o fixed.txt   # fix a UTF-8 file, line by line
pdf-arabic-fix demo -o before-after.pdf       # build the page shown at the top
```

`--tashkeel keep|strip`, `--direction auto|rtl|ltr`, `--shape-only` and
`--no-ligatures` are available on `text` and `file`.

## What it does

* **Shaping.** Maps each letter to its isolated, initial, medial or final
  presentation form, so letters join. The table is read back from the Unicode
  Arabic Presentation Forms blocks, which is why it covers Persian, Urdu and
  the Arabic Supplement letters too, not just the 28 Arabic ones.
* **Lam-alef.** `لا لأ لإ لآ` become the single lam-alef ligature (isolated or
  final, depending on what comes before).
* **The Allah ligature.** `الله` becomes ﷲ where it stands on its own
  (`والله` too). It is skipped when the alef is already joined to the previous
  letter (`بالله`), when the word continues after the heh (`اللهم`), and when a
  mark sits inside the sequence, so nothing is swallowed.
* **ZWNJ.** A zero-width non-joiner stops the join without being drawn and
  without becoming a space, so Persian `می‌ز` keeps its shape. The character
  itself is not kept: it is not on the page, so it is not in extracted text.
* **Harakat.** Marks are transparent to joining, so `بَيْت` joins exactly like
  `بيت`. `tashkeel="strip"` removes them. The ReportLab and fpdf2 helpers strip
  them by default, because both advance the pen by each glyph's own width and
  would draw a mark after its base instead of above it. Pass
  `tashkeel="keep"` if your text has none.
* **Bidirectional order.** Runs the Unicode bidi algorithm per line, so mixed
  Arabic/English/numbers read correctly: `تقرير PDF عن 2026` keeps `PDF` and
  `2026` in the right place, parentheses mirror, and Arabic-Indic digits stay
  put.
* **Wrapping.** Paragraphs are wrapped in logical order and each line is
  reordered on its own. Reordering first and wrapping second is what puts the
  last line of a paragraph at the top.

## Fonts

Shaping maps text to the Arabic Presentation Forms code points, so **the font
you draw with has to contain those glyphs**. Practically every Arabic font
does: Amiri (bundled), Noto Naskh Arabic, Noto Sans Arabic, Cairo, Tajawal,
Scheherazade and DejaVu Sans were all checked. If a font draws empty boxes or
unjoined letters, that is the first thing to check.

To use your own font:

```python
register_font("Cairo", "/usr/share/fonts/truetype/cairo/Cairo-Regular.ttf")   # ReportLab
add_arabic_font(pdf, "Cairo", "/path/Cairo.ttf")                              # fpdf2
```

## Limitations

* ReportLab does not apply OpenType `GPOS`, so harakat cannot be positioned
  above their base letter. That is why the helpers strip them by default.
* **Copy, search and extraction.** What the page shows and what the extracted
  text says are two different strings. The visual text is the shaped, reordered
  string; the logical text is what you passed in, and the two are not the same
  characters in the same order. The page stores presentation forms, so a reader
  hands back U+FE70-U+FEFF, not the letters you passed in, and a literal search
  for the logical string does not match. Which order you get depends on the
  extractor: `pypdf`, `pdftotext` and PDFium return the forms in logical order,
  so `unicodedata.normalize("NFKC", extracted)` gives the original string back
  for a pure Arabic line, while `pdfminer.six` and `pdfplumber` (which sits on
  it) return them in visual order, so pure Arabic comes back reversed there.
  Mixed content moves: with
  `نمت المبيعات بنسبة 27%` the number comes back at the front of the line. One
  lam-alef ligature is a single character on the page and two after NFKC, so
  character offsets do not line up. `pdftotext` keeps the order and wraps each
  run in bidi control characters instead. A ZWNJ is dropped before drawing,
  because it is a zero-width control with no glyph of its own: the join is
  correctly prevented, but the character never reaches the page, so `می‌ز`
  extracts as `میز`. If exact extraction matters, normalize before comparing
  and do not rely on offsets.
  `tests/test_extraction.py` pins all of this, and `tests/test_extractors.py`
  pins the matrix per extractor: one test each for pypdf, pdfminer.six,
  pdfplumber, pdftotext and PDFium, so a release that flips one of them turns a
  test red.
* No kashida justification, no bidi mirroring of custom characters, no
  Arabic-script line breaking rules (`textwrap`-style wrapping on spaces is
  used, which is what Arabic prose needs).
* A single word longer than the available width is left on its own line rather
  than broken.
* The high-level helpers cover ReportLab's canvas API and fpdf2's `cell` /
  `multi_cell`. Platypus `Paragraph` and other layout engines need the raw
  `fix()` string.

## بالعربي

المكتبة دي بتخلّي العربي يطلع صح في ملفات PDF اللي بيتولّدها كودك:

* بتربط الحروف ببعضها (أول الكلمة، وسطها، آخرها، ومنفصلة) وبتعمل لام ألف.
* بترتّب النص من اليمين للشمال، والأرقام والكلمات الإنجليزية جوّه العربي بتفضل في مكانها.
* بتكسّر السطر قبل الترتيب، عشان آخر سطر في الفقرة يفضل آخرها.
* فيها أوامر جاهزة لـ ReportLab و fpdf2، وأداة سطر أوامر.

```bash
pip install "pdf-arabic-fix[all]"
pdf-arabic-fix text "تقرير أداء المتجر"
```

مهم: الخط اللي بترسم بيه لازم يكون فيه الحروف العربية بأشكالها (Presentation
Forms). خط Amiri مرفق مع المكتبة وبيشتغل من غير أي إعداد.

## Development

```bash
git clone https://github.com/abdobostawe97/pdf-arabic-fix
cd pdf-arabic-fix
pip install -e ".[dev]"
pytest
```

The shaping tests cross-check every word in a corpus against
[`arabic-reshaper`](https://github.com/AVVA/arabic-reshaper), an independent
implementation, so a regression in the joining table fails the suite.

The extraction tests generate a PDF with `draw_paragraph`, read it back with
`pypdf`, and compare against the input after NFKC. They pass for pure Arabic,
and the cases that do not round-trip are pinned as tests rather than hidden.

## License

MIT. The bundled Amiri font is under the SIL Open Font License 1.1
(`src/pdf_arabic_fix/fonts/LICENSE-AMIRI.txt`).
