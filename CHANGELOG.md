# Changelog

## 1.0.6 - 2026-12-21

* `tests/test_extractors.py`: one pinned test per extractor (pypdf,
  pdfminer.six, pdfplumber, pdftotext, PDFium), covering order, presentation
  forms versus base letters, and bidi control characters. Extractors that are
  not installed skip; CI installs all of them plus poppler.
* README: says the extractor matrix is pinned by tests.

## 1.0.5 - 2026-12-21

* README: the extraction limitation now names the extractor difference as well
  (pypdf, pdftotext and PDFium return logical order; pdfminer.six and
  pdfplumber return visual order). Documentation only.

## 1.0.4 - 2026-12-21

* README: the extraction limitation now starts with the visual/logical
  distinction.
* No code change. `/ActualText` marked content was measured across five
  extractors and deliberately not added: three ignore it, and the two that
  honour it return the marked string reversed, so it breaks the pure-Arabic
  case that works today.

## 1.0.3 - 2026-12-21

* Extraction tests for Persian (گ چ پ ژ round-trip exactly, same as Arabic)
  and for ZWNJ: the join is prevented, the character itself is not preserved.
* The mixed-direction test now pins the exact extracted order instead of a
  prefix, so a future change has to move a pinned expectation on purpose.
* README: the ZWNJ loss in extracted text is documented with the extraction
  limitation.

## 1.0.2 - 2026-12-21

* Round-trip tests (`tests/test_extraction.py`): generate with
  `draw_paragraph`, extract with `pypdf`, compare after NFKC. They pin what
  actually comes back, including the mixed-direction case and the lam-alef
  offset shift.
* Persian coverage: gaf, cheh, peh and jeh joining, and ZWNJ stopping a join
  without being drawn or turned into a space.
* README: documented the copy/search/extraction limitation, and ZWNJ support.

## 1.0.1 - 2026-12-21

* Pin `reportlab` below 4.3 on Python 3.9 in the `reportlab`, `all` and `dev`
  extras. ReportLab's newer releases require Python 3.10+, and on 3.9 pip
  installed one that raises `ImportError` on import. The package code is
  unchanged.

## 1.0.0 - 2026-12-21

First release.

* `fix()`, `reshape()`, `reorder()`: Arabic shaping (isolated / initial /
  medial / final forms), lam-alef and Allah ligatures, harakat handling, and
  per-line bidirectional ordering.
* Shaping table generated from the Unicode Arabic Presentation Forms blocks,
  so it covers Arabic Supplement and Extended letters as well.
* ReportLab helpers: `register_font`, `draw_text`, `draw_paragraph`, `measure`.
* fpdf2 helpers: `add_arabic_font`, `cell`, `multi_cell`, with a no-op when
  fpdf2 is already shaping through `uharfbuzz`.
* Logical-order wrapping (`wrap_to_width`) so paragraphs wrap before they are
  reordered.
* CLI: `pdf-arabic-fix text`, `file`, `demo`.
* Bundled Amiri font (SIL OFL 1.1) and a before/after demo page.
