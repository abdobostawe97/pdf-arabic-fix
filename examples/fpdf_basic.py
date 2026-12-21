"""fpdf2: the same kind of block, using the fpdf2 helpers.

Run: python examples/fpdf_basic.py
"""

from fpdf import FPDF

from pdf_arabic_fix.fpdf_helper import add_arabic_font, cell, multi_cell


def main() -> str:
    path = "fpdf_example.pdf"
    pdf = FPDF()
    add_arabic_font(pdf)
    pdf.add_page()
    pdf.set_font("Amiri", size=18)
    cell(pdf, 0, 12, "فاتورة رقم 1042", align="R", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Amiri", size=11)
    cell(
        pdf,
        0,
        8,
        "التاريخ: 21 ديسمبر 2026 — الحالة: مدفوعة",
        align="R",
        new_x="LMARGIN",
        new_y="NEXT",
    )
    pdf.ln(4)
    multi_cell(
        pdf,
        0,
        7,
        "شكرًا لتعاملكم معنا. فيما يلي تفاصيل الطلب، وقد تم خصم 5% بمناسبة العرض "
        "السنوي. للاستفسار عن أي بند اتصل بالدعم على 01000000000.",
        align="R",
    )
    pdf.ln(3)
    for row in (
        "لوحة مفاتيح ميكانيكية — 2 × 1,450 جنيه",
        "ماوس لاسلكي — 1 × 620 جنيه",
        "شاشة 24 بوصة — 1 × 5,300 جنيه",
    ):
        cell(pdf, 0, 8, "• " + row, align="R", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)
    pdf.set_font("Amiri", size=14)
    cell(pdf, 0, 10, "الإجمالي: 8,820 جنيه", align="R", new_x="LMARGIN", new_y="NEXT")
    pdf.output(path)
    print(f"wrote {path}")
    return path


if __name__ == "__main__":
    main()
