# Changelog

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
