"""ReportLab: a small invoice-like block with Arabic text.

Run: python examples/reportlab_basic.py
"""

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from pdf_arabic_fix.reportlab_helper import draw_paragraph, draw_text, register_font


def main() -> str:
    register_font()
    path = "reportlab_example.pdf"
    page_w, page_h = A4
    margin = 48
    width = page_w - 2 * margin

    c = canvas.Canvas(path, pagesize=A4)
    draw_text(c, page_w - margin, page_h - 70, "فاتورة رقم 1042", size=20)
    draw_text(
        c,
        page_w - margin,
        page_h - 96,
        "التاريخ: 21 ديسمبر 2026 — الحالة: مدفوعة",
        size=11,
        color=HexColor("#5b6473"),
    )
    draw_paragraph(
        c,
        "شكرًا لتعاملكم معنا. فيما يلي تفاصيل الطلب، وقد تم خصم 5% بمناسبة العرض "
        "السنوي. للاستفسار عن أي بند اتصل بالدعم على 01000000000.",
        margin,
        page_h - 130,
        width,
        size=12,
    )
    rows = [
        "لوحة مفاتيح ميكانيكية — 2 × 1,450 جنيه",
        "ماوس لاسلكي — 1 × 620 جنيه",
        "شاشة 24 بوصة — 1 × 5,300 جنيه",
    ]
    y = page_h - 240
    for row in rows:
        draw_text(c, page_w - margin, y, "• " + row, size=12)
        y -= 24
    draw_text(c, page_w - margin, y - 12, "الإجمالي: 8,820 جنيه", size=14)
    c.showPage()
    c.save()
    print(f"wrote {path}")
    return path


if __name__ == "__main__":
    main()
