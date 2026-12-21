import pytest

from pdf_arabic_fix import fix, fix_lines, joining_type, remove_tashkeel, reorder, reshape
from pdf_arabic_fix.core import wrap_to_width

WORDS = [
    "سلام",
    "عليكم",
    "مرحبا",
    "العربية",
    "لا",
    "لأ",
    "لإ",
    "لآ",
    "بلا",
    "السلام عليكم ورحمة الله",
    "كتاب",
    "مدرسة",
    "استقلال",
    "الأسئلة الشائعة",
    "شكراً جزيلاً",
    "مَرْحَبًا",
    "اللغة العربية",
    "تطبيق",
    "مبرمج",
    "مهندس",
    "أسوان",
    "القاهرة",
    "الجمهورية العربية المتحدة",
    "دولة",
    "وظيفة",
    "استقالة",
    "لا إله إلا الله",
    "أهلاً وسهلاً",
    "معًا",
    "بعضهم",
    "يتعلم",
    "نستطيع",
    "المستشفى",
    "أرجو المساعدة",
    "تقرير",
    "التقرير السنوي",
    "بيانات",
    "جدول",
    "الأسعار",
    "خصم",
]


def test_lam_alef_becomes_one_glyph():
    shaped = reshape("لا")
    assert len(shaped) == 1
    assert ord(shaped) == 0xFEFB  # ARABIC LIGATURE LAM WITH ALEF ISOLATED FORM


def test_lam_alef_after_connecting_letter_is_final():
    shaped = reshape("بلا")
    assert ord(shaped[1]) == 0xFEFC  # ARABIC LIGATURE LAM WITH ALEF FINAL FORM


def test_lam_alef_ligature_can_be_disabled():
    shaped = reshape("لا", ligatures=False)
    assert [ord(c) for c in shaped] == [0xFEDF, 0xFE8E]  # lam initial, alef final


def test_joining_types():
    assert joining_type("ب") == "D"
    assert joining_type("ا") == "R"
    assert joining_type("ـ") == "C"
    assert joining_type("َ") == "T"
    assert joining_type("x") == "U"
    assert joining_type(" ").startswith("U")


def test_letters_join_both_ways():
    # ب ي ت : beh initial, yeh medial, teh final
    assert [ord(c) for c in reshape("بيت")] == [0xFE91, 0xFEF4, 0xFE96]


def test_right_joining_letter_breaks_the_join():
    # د ا ر : dal cannot join forward, so alef and reh stay isolated
    assert [ord(c) for c in reshape("دار")] == [0xFEA9, 0xFE8D, 0xFEAD]


def test_harakat_are_transparent_to_joining():
    with_marks = reshape("بَيْت")
    without_marks = reshape("بيت")
    assert [c for c in with_marks if c not in "َْ"] == list(without_marks)


def test_tashkeel_can_be_stripped():
    assert remove_tashkeel("مَرْحَبًا") == "مرحبا"
    assert "َ" not in reshape("مَرْحَبًا", tashkeel="strip")
    with pytest.raises(ValueError):
        reshape("سلام", tashkeel="sometimes")


def test_fix_returns_visual_order():
    fixed = fix("سلام")
    # visual order is right-to-left, so the leftmost character is the last letter
    assert fixed[0] == chr(0xFEE1)  # meem isolated


def test_fix_keeps_latin_and_digits_readable():
    fixed = fix("تقرير PDF عن 2026")
    assert "PDF" in fixed
    assert "2026" in fixed


def test_fix_leaves_latin_alone():
    assert fix("hello world") == "hello world"


def test_fix_handles_multiple_lines_separately():
    lines = fix_lines("سلام\nعليكم")
    assert len(lines) == 2
    assert lines[0] == fix("سلام")
    assert lines[1] == fix("عليكم")


def test_reorder_rejects_unknown_direction():
    with pytest.raises(ValueError):
        reorder("سلام", direction="sideways")


def test_wrap_to_width_wraps_before_reordering():
    def measure(text):
        return len(text) * 10

    lines = wrap_to_width("one two three four", measure, 100)
    assert lines == ["one two", "three four"]


def test_wrap_to_width_keeps_long_words_whole():
    lines = wrap_to_width("a supercalifragilistic b", lambda t: len(t) * 10, 50)
    assert "supercalifragilistic" in lines


def test_allah_ligature():
    assert reshape("الله") == chr(0xFDF2)
    assert reshape("والله") == chr(0xFEED) + chr(0xFDF2)
    # the alef is already joined to the beh, so the isolated ligature cannot be used
    assert chr(0xFDF2) not in reshape("بالله")
    # a mark inside the sequence is kept, so the ligature is not used
    assert chr(0xFDF2) not in reshape("اللَّه")
    # the heh joins forward to the meem, so the word is not the isolated ligature
    assert chr(0xFDF2) not in reshape("اللهم")
    assert chr(0xFDF2) not in reshape("الله", ligatures=False)


def test_matches_arabic_reshaper():
    """Cross-check the shaping table against an independent implementation."""
    reshaper = pytest.importorskip("arabic_reshaper")
    oracle = reshaper.ArabicReshaper(
        configuration={"delete_harakat": False, "support_ligatures": True}
    )
    for word in WORDS:
        assert reshape(word) == oracle.reshape(word), word


def test_matches_arabic_reshaper_without_ligatures():
    reshaper = pytest.importorskip("arabic_reshaper")
    oracle = reshaper.ArabicReshaper(
        configuration={"delete_harakat": False, "support_ligatures": False}
    )
    for word in WORDS:
        assert reshape(word, ligatures=False) == oracle.reshape(word), word

def test_persian_letters_join():
    # گ چ پ ژ sit in the Arabic Supplement and Presentation Forms blocks
    assert [ord(c) for c in reshape("گچ")] == [0xFB94, 0xFB7B]  # gaf initial, cheh final
    shaped = reshape("پژوهش")
    assert all(0xFB50 <= ord(c) <= 0xFEFF for c in shaped)


def test_zwnj_prevents_joining_without_becoming_a_space():
    joined = reshape("میز")          # meem, farsi yeh, zain
    separated = reshape("می\u200cز")  # the same word with a ZWNJ after the yeh
    assert "\u200c" not in separated   # the control character is not drawn
    assert " " not in separated        # and it is not turned into a space
    assert separated != joined         # but it does stop the join
    assert [ord(c) for c in separated] == [0xFEE3, 0xFBFD, 0xFEAF]  # all isolated
    assert [ord(c) for c in joined] == [0xFEE3, 0xFBFF, 0xFEB0]    # yeh medial, zain final
