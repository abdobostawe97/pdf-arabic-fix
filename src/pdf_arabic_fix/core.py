"""Turn logical-order Arabic text into a string a PDF writer can draw as-is.

A PDF text call (ReportLab's ``drawString``, fpdf2's ``cell``) draws glyphs
left to right, one at a time. Arabic needs two things those calls do not do:

1. **Shaping** - the letters have to be mapped to their contextual shapes
   (isolated / initial / medial / final) and joined, and lam+alef has to
   become the single lam-alef ligature. :func:`reshape` does this.
2. **Reordering** - the string has to be put in visual order (right to left),
   with numbers, Latin words and parentheses staying readable. :func:`reorder`
   does this with the Unicode bidirectional algorithm.

:func:`fix` runs both and returns the string to draw.
"""

from __future__ import annotations

import unicodedata as _ud
from typing import Callable, Dict, List, Optional, Tuple

__all__ = [
    "fix",
    "fix_lines",
    "joining_type",
    "remove_tashkeel",
    "reorder",
    "reshape",
    "wrap_to_width",
]

_TATWEEL = 0x0640
_ZWJ = 0x200D
_ZWNJ = 0x200C
_LAM = 0x0644
_HEH = 0x0647
_ALEF = 0x0627
_ALLAH_LIGATURE = 0xFDF2  # ARABIC LIGATURE ALLAH ISOLATED FORM
_ALEF_VARIANTS = frozenset({0x0622, 0x0623, 0x0625, 0x0627})
_FORM_NAMES = ("isolated", "final", "initial", "medial")


def _build_tables() -> Tuple[Dict[int, Dict[str, int]], Dict[Tuple[int, int, str], int]]:
    """Read the Arabic Presentation Forms blocks back into a shaping table.

    Every code point in U+FB50-U+FDFF and U+FE70-U+FEFF carries a compatibility
    decomposition naming the letter it stands for and the shape it is, e.g.
    ``<initial> 0628`` for ``FE91``. That is enough to know, for each letter,
    which shapes exist (and therefore whether it joins to the next letter at
    all) and which code point draws each shape.
    """
    by_base: Dict[int, Dict[str, int]] = {}
    ligatures: Dict[Tuple[int, int, str], int] = {}
    for block in (range(0xFB50, 0xFE00), range(0xFE70, 0xFF00)):
        for cp in block:
            decomposition = _ud.decomposition(chr(cp))
            if not decomposition.startswith("<"):
                continue
            tag, _, rest = decomposition.partition(">")
            form = tag.lstrip("<").strip()
            if form not in _FORM_NAMES:
                continue
            try:
                bases = [int(part, 16) for part in rest.split()]
            except ValueError:
                continue
            if len(bases) == 1:
                by_base.setdefault(bases[0], {})[form] = cp
            elif len(bases) == 2 and bases[0] == _LAM and bases[1] in _ALEF_VARIANTS:
                ligatures[(bases[0], bases[1], form)] = cp
    return by_base, ligatures


_FORMS_BY_BASE, _LIGATURES = _build_tables()


def _is_transparent(cp: int) -> bool:
    """True for harakat and other combining marks (they do not break a join)."""
    if cp in (_ZWJ, _ZWNJ):
        return False
    return _ud.category(chr(cp)) in ("Mn", "Me")


def joining_type(ch: str) -> str:
    """Arabic joining type of ``ch``.

    ``"D"`` dual-joining (connects on both sides), ``"R"`` right-joining
    (connects only to the letter before it), ``"C"`` join-causing (tatweel,
    ZWJ), ``"T"`` transparent (a mark), ``"U"`` non-joining.
    """
    cp = ord(ch)
    if cp in (_ZWJ, _TATWEEL):
        return "C"
    if _is_transparent(cp):
        return "T"
    forms = _FORMS_BY_BASE.get(cp)
    if forms is not None:
        if "medial" in forms:
            return "D"
        if "final" in forms:
            return "R"
        return "U"
    if _ud.name(ch, "").startswith("ARABIC LETTER"):
        # A letter outside the presentation-form blocks (Arabic Supplement and
        # Extended). Assume it joins on both sides; if the font lacks the shape
        # it falls back to the isolated form.
        return "D"
    return "U"


def remove_tashkeel(text: str) -> str:
    """Drop harakat and other combining marks."""
    return "".join(ch for ch in text if _ud.category(ch) not in ("Mn", "Me"))


def _prev_index(cps: List[int], i: int) -> Optional[int]:
    j = i - 1
    while j >= 0:
        cp = cps[j]
        if cp == _ZWNJ:
            return None
        if _is_transparent(cp):
            j -= 1
            continue
        return j
    return None


def _next_index(cps: List[int], i: int) -> Optional[int]:
    j = i + 1
    while j < len(cps):
        cp = cps[j]
        if cp == _ZWNJ:
            return None
        if _is_transparent(cp):
            j += 1
            continue
        return j
    return None


def reshape(text: str, *, ligatures: bool = True, tashkeel: str = "keep") -> str:
    """Map Arabic letters to their contextual presentation forms.

    The result is still in logical order; run :func:`reorder` (or just use
    :func:`fix`) to get visual order.

    ``tashkeel`` is ``"keep"`` or ``"strip"``. Keep it when the drawing layer
    can place combining marks; strip it for ReportLab and fpdf2, which advance
    the pen by each glyph's own width and therefore draw a mark after its base
    instead of above it.
    """
    if tashkeel == "strip":
        text = remove_tashkeel(text)
    elif tashkeel != "keep":
        raise ValueError("tashkeel must be 'keep' or 'strip'")

    cps = [ord(ch) for ch in text]
    out: List[str] = []
    i = 0
    while i < len(cps):
        cp = cps[i]
        if cp in (_ZWJ, _ZWNJ):
            i += 1
            continue
        kind = joining_type(chr(cp))
        if kind in ("T", "U") or cp == _TATWEEL:
            out.append(chr(cp))
            i += 1
            continue

        prev_i = _prev_index(cps, i)
        next_i = _next_index(cps, i)
        joins_prev = (
            prev_i is not None
            and kind in ("D", "R")
            and joining_type(chr(cps[prev_i])) in ("D", "C")
        )
        joins_next = (
            next_i is not None
            and kind in ("D", "C")
            and joining_type(chr(cps[next_i])) in ("D", "R")
        )

        if ligatures and cp == _ALEF and not joins_prev:
            # alef + lam + lam + heh -> the Allah ligature. It is a single
            # isolated glyph, so it is only used where the alef is not already
            # joined to the letter before it, and only when no mark sits inside
            # the sequence (a shadda on the second lam would be swallowed).
            lam1 = _next_index(cps, i)
            if lam1 is not None and cps[lam1] == _LAM and lam1 == i + 1:
                lam2 = _next_index(cps, lam1)
                if lam2 is not None and cps[lam2] == _LAM and lam2 == lam1 + 1:
                    heh = _next_index(cps, lam2)
                    if heh is not None and cps[heh] == _HEH and heh == lam2 + 1:
                        after = _next_index(cps, heh)
                        joins_after = (
                            after is not None
                            and joining_type(chr(cps[after])) in ("D", "R")
                        )
                        if not joins_after:
                            out.append(chr(_ALLAH_LIGATURE))
                            i = heh + 1
                            continue

        if ligatures and cp == _LAM and next_i is not None and cps[next_i] in _ALEF_VARIANTS:
            form = "final" if joins_prev else "isolated"
            ligature = _LIGATURES.get((_LAM, cps[next_i], form))
            if ligature is not None:
                out.append(chr(ligature))
                # marks written between lam and alef stay after the ligature
                out.extend(chr(cp_) for cp_ in cps[i + 1:next_i])
                i = next_i + 1
                continue

        form = (
            "medial"
            if joins_prev and joins_next
            else "final"
            if joins_prev
            else "initial"
            if joins_next
            else "isolated"
        )
        forms = _FORMS_BY_BASE.get(cp, {})
        out.append(chr(forms.get(form) or forms.get("isolated") or cp))
        i += 1
    return "".join(out)


def reorder(text: str, *, direction: str = "auto") -> str:
    """Put already-shaped text into visual order, line by line.

    Lines are handled one at a time on purpose: the bidirectional algorithm
    has to run on a single line, and running it on a whole paragraph before
    wrapping is what puts the last words of a paragraph on the wrong side.
    """
    if direction not in ("auto", "rtl", "ltr"):
        raise ValueError("direction must be 'auto', 'rtl' or 'ltr'")
    from bidi import get_display

    base_dir = {"auto": None, "rtl": "R", "ltr": "L"}[direction]
    return "\n".join(
        get_display(line, base_dir=base_dir) if line else line for line in text.split("\n")
    )


def fix(
    text: str,
    *,
    tashkeel: str = "keep",
    ligatures: bool = True,
    direction: str = "auto",
) -> str:
    """Shape and reorder ``text``; the result is ready for a plain text call."""
    shaped = reshape(text, ligatures=ligatures, tashkeel=tashkeel)
    return reorder(shaped, direction=direction)


def fix_lines(text: str, **kwargs) -> List[str]:
    """``fix`` each line of a multi-line string and return the lines."""
    return [fix(line, **kwargs) for line in text.split("\n")]


def wrap_to_width(
    text: str,
    measure: Callable[[str], float],
    max_width: float,
) -> List[str]:
    """Greedy word wrap in logical order.

    ``measure`` takes a logical-order string and returns its drawn width, so
    wrapping happens before reordering (wrapping a visual-order string splits
    it in the wrong place). A single word wider than ``max_width`` is left on
    its own line rather than broken.
    """
    lines: List[str] = []
    for paragraph in text.split("\n"):
        if not paragraph.strip():
            lines.append("")
            continue
        current = ""
        for word in paragraph.split():
            candidate = word if not current else current + " " + word
            if not current or measure(candidate) <= max_width:
                current = candidate
            else:
                lines.append(current)
                current = word
        if current:
            lines.append(current)
    return lines
