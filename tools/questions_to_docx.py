"""questions.js dagi barcha savollarni Word (.docx) fayliga chiqaradi.

Ishlatish:
    python3 tools/questions_to_docx.py questions.js Barcha_test_savollari.docx

To'g'ri variant oldida "+" belgisi turadi va u qalin yashil rangda yoziladi.
"""
import json
import sys

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

LETTERS = "ABCD"
GREEN = RGBColor(0x15, 0x7A, 0x3C)
BLUE = RGBColor(0x25, 0x47, 0xC4)
GREY = RGBColor(0x5D, 0x66, 0x80)


def load(path):
    text = open(path, encoding="utf-8").read()
    start = text.index("{")
    end = text.rindex("}") + 1
    return json.loads(text[start:end])["sections"]


def set_font(style, name, size):
    style.font.name = name
    style.font.size = Pt(size)
    rpr = style.element.get_or_add_rPr()
    fonts = rpr.get_or_add_rFonts()
    for attr in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        fonts.attrib.pop(qn(attr), None)
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        fonts.set(qn(attr), name)


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else "questions.js"
    dst = sys.argv[2] if len(sys.argv) > 2 else "Barcha_test_savollari.docx"
    sections = load(src)
    total = sum(len(s["q"]) for s in sections)

    doc = Document()
    for sec in doc.sections:
        sec.top_margin = sec.bottom_margin = Cm(2)
        sec.left_margin = Cm(2.5)
        sec.right_margin = Cm(1.5)
    set_font(doc.styles["Normal"], "Times New Roman", 12)
    doc.styles["Normal"].paragraph_format.space_after = Pt(0)
    for name, size in (("Title", 20), ("Heading 1", 15)):
        set_font(doc.styles[name], "Times New Roman", size)
        doc.styles[name].font.color.rgb = BLUE
        doc.styles[name].font.bold = True

    t = doc.add_paragraph("Barcha test savollari", style="Title")
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(f"Jami: {total} ta savol, {len(sections)} ta bo‘lim. "
                  "Har bir savolda 4 ta variant; to‘g‘ri javob oldida “+” belgisi.")
    r.italic = True
    r.font.color.rgb = GREY
    p.paragraph_format.space_after = Pt(14)

    doc.add_paragraph("Mundarija").runs[0].bold = True
    for s in sections:
        doc.add_paragraph(f"{s['id']}. {s['title']} — {len(s['q'])} ta savol")

    for s in sections:
        h = doc.add_paragraph(f"{s['id']}. {s['title']}", style="Heading 1")
        h.paragraph_format.page_break_before = True
        c = doc.add_paragraph()
        cr = c.add_run(f"{len(s['q'])} ta savol")
        cr.italic = True
        cr.font.color.rgb = GREY
        c.paragraph_format.space_after = Pt(8)
        for n, text, opts, ans in s["q"]:
            qp = doc.add_paragraph()
            qp.paragraph_format.space_before = Pt(8)
            qp.paragraph_format.keep_with_next = True
            qp.add_run(f"{n}. {text}").bold = True
            for i, opt in enumerate(opts):
                op = doc.add_paragraph()
                op.paragraph_format.left_indent = Cm(0.6)
                if i < len(opts) - 1:
                    op.paragraph_format.keep_with_next = True
                run = op.add_run(("+" if i == ans else "") + f"{LETTERS[i]}) {opt}")
                if i == ans:
                    run.bold = True
                    run.font.color.rgb = GREEN

    doc.save(dst)
    print(f"{len(sections)} ta bo'lim, {total} ta savol -> {dst}")


if __name__ == "__main__":
    main()
