#!/usr/bin/env python3
"""Render a block format business letter (.docx) from a JSON spec, to references/standard.md.

Usage:  python3 build_letter.py spec.json out.docx

Spec (identity fields come from the rules file. A missing one renders as a [PLACEHOLDER] that
qc_letter.py refuses to pass, so nothing ships half filled):

{
  "letterhead": false,                       true when the letter prints on letterhead: no return address
  "return_address": ["41 Orchard Lane", "Larkfield, OR 97999"],   street, then city, state, ZIP. No name.
  "date": "2026-11-30",                      ISO date, rendered "November 30, 2026"
  "recipient": ["<PERSON>", "Job title", "Organization", "Street", "City, ST 00000"],
  "attention": "Attention: Records Office",  optional
  "subject": "Phrase naming the topic",      optional, printed as "Subject: ..."
  "salutation": "Dear <PERSON>:",
  "paragraphs": ["...", {"text": "optional lead in", "bullets": ["...", "..."]}, "..."],
  "close": "Sincerely,",                     default "Sincerely,"
  "name": "Name as it prints",
  "title_lines": ["Title", "Organization"],  optional, directly below the name
  "enclosures": ["Exact title one", "Exact title two"],   optional
  "cc": ["<PERSON>"],                        optional
  "label": false,                            true prints the assisted work line in the footer
  "author": "Name for the file properties"   optional
}

Layout (references/standard.md section 1):
- Times New Roman 12, one inch margins, every line flush left, no indents.
- Line pitch pinned at 13.8 pt, zero space before and after, every blank line a real empty paragraph.
- Return address, then the date on the next line. Inside address on the second line below the date.
- Attention, subject, salutation, and body each on the second line below the element before.
- Close on the second line below the body. Typed name on the fifth line below the close.
- Enclosure line on the second line below the signature block, cc on the second line below that.
- Pages after the first carry the recipient, the page number, and the date at the top margin.
- Widow and orphan control on, and the last body lines stay with the close and signature.
"""
import json
import re
import sys
from datetime import datetime

try:
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Inches, Pt
except ImportError:
    sys.exit("python-docx is required: pip install python-docx")

LINE = Pt(13.8)
LABEL_LINE = "Drafted with AI assistance (Dolan AI). The author owns the words."
BULLET_INDENT = 0.25


def ph(name):
    return f"[{name.upper()}]"


def fmt_date(s):
    if not s:
        return ph("date")
    try:
        d = datetime.strptime(s, "%Y-%m-%d")
    except ValueError:
        return s
    return f"{d.strftime('%B')} {d.day}, {d.year}"


def tnr(run, size=12):
    run.font.name = "Times New Roman"
    run.font.size = Pt(size)
    rpr = run._element.get_or_add_rPr()
    rpr.get_or_add_rFonts().set(qn("w:eastAsia"), "Times New Roman")


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    out = sys.argv[2]

    d = Document()
    st = d.styles["Normal"]
    st.font.name = "Times New Roman"
    st.font.size = Pt(12)
    st.element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), "Times New Roman")
    pf = st.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.line_spacing = LINE
    pf.widow_control = True
    sec = d.sections[0]
    sec.page_width, sec.page_height = Inches(8.5), Inches(11)
    sec.top_margin = sec.bottom_margin = sec.left_margin = sec.right_margin = Inches(1.0)
    sec.header_distance = Inches(0.5)
    sec.footer_distance = Inches(0.5)
    sec.different_first_page_header_footer = True

    def para(text="", keep=False, left=0.0, hang=0.0):
        p = d.add_paragraph()
        f = p.paragraph_format
        f.space_before = Pt(0)
        f.space_after = Pt(0)
        f.line_spacing = LINE
        f.widow_control = True
        if left:
            f.left_indent = Inches(left)
            f.first_line_indent = Inches(-hang)
            f.tab_stops.add_tab_stop(Inches(left), WD_TAB_ALIGNMENT.LEFT)
        if keep:
            f.keep_with_next = True
        if text:
            p.add_run(text)          # one run per line, so substitute.py finds every label whole
        return p

    def blank(n=1, keep=False):
        for _ in range(n):
            para(keep=keep)

    # ---- heading ------------------------------------------------------------
    date = fmt_date(spec.get("date"))
    if not spec.get("letterhead"):
        for line in spec.get("return_address") or [ph("return address")]:
            para(line)
    para(date)
    blank()
    recipient = spec.get("recipient") or [ph("recipient")]
    for line in recipient:
        para(line)
    if spec.get("attention"):
        blank()
        para(spec["attention"])
    if spec.get("subject"):
        blank()
        para("Subject: " + spec["subject"])
    blank()
    para(spec.get("salutation") or ph("salutation"))
    blank()

    # ---- body ---------------------------------------------------------------
    body = list(spec.get("paragraphs") or [ph("body")])
    for i, item in enumerate(body):
        last = i == len(body) - 1
        if isinstance(item, str):
            item = {"text": item}
        if item.get("text"):
            para(item["text"], keep=last and not item.get("bullets"))
        for j, b in enumerate(item.get("bullets") or []):
            para("•\t" + b, keep=last and j == len(item["bullets"]) - 1, left=BULLET_INDENT, hang=BULLET_INDENT)
        blank(keep=last)

    # ---- close and signature: typed name on the fifth line below the close --
    para(spec.get("close") or "Sincerely,", keep=True)
    blank(4, keep=True)
    lines = [spec.get("name") or ph("name")] + list(spec.get("title_lines") or [])
    encl = spec.get("enclosures") or []
    tail = bool(encl or spec.get("cc"))
    for k, line in enumerate(lines):
        para(line, keep=k < len(lines) - 1 or tail)     # the notations stay on the page with the signature
    if encl:
        blank(keep=True)
        para("Enclosure:" if len(encl) == 1 else "Enclosures:", keep=True)
        for n, t in enumerate(encl):
            para(t, keep=n < len(encl) - 1 or bool(spec.get("cc")))
    if spec.get("cc"):
        blank(keep=True)
        para("cc: " + ", ".join(spec["cc"]))

    # ---- continuation header: recipient, page, date at the top margin -------
    h = sec.header
    first_line = recipient[0]
    hp = h.paragraphs[0]
    hp.paragraph_format.space_before = Pt(36)        # 0.5 inch header distance plus 36 pt puts it on the margin
    hp.paragraph_format.line_spacing = LINE
    tnr(hp.add_run(first_line))
    p2 = h.add_paragraph()
    p2.paragraph_format.line_spacing = LINE
    tnr(p2.add_run("Page "))
    r = p2.add_run()
    tnr(r)
    for tag, txt in (("begin", None), (None, "PAGE"), ("end", None)):
        if tag:
            e = OxmlElement("w:fldChar")
            e.set(qn("w:fldCharType"), tag)
        else:
            e = OxmlElement("w:instrText")
            e.set(qn("xml:space"), "preserve")
            e.text = txt
        r._r.append(e)
    p3 = h.add_paragraph()
    p3.paragraph_format.line_spacing = LINE
    p3.paragraph_format.space_after = Pt(13.8)       # body resumes on the second line below the date
    tnr(p3.add_run(date))

    # ---- assisted work label ------------------------------------------------
    if spec.get("label"):
        for ft in (sec.first_page_footer, sec.footer):
            lp = ft.paragraphs[0]
            lp.alignment = WD_ALIGN_PARAGRAPH.CENTER
            tnr(lp.add_run(LABEL_LINE), 8)
        d.core_properties.comments = LABEL_LINE
    if spec.get("author"):
        d.core_properties.author = spec["author"]
        d.core_properties.last_modified_by = spec["author"]
    d.core_properties.title = spec.get("subject") or "Letter"
    d.save(out)

    text = "\n".join(p.text for p in d.paragraphs)
    missing = sorted(set(re.findall(r"\[[A-Z][A-Z ]+\]", text)))
    print(f"wrote {out}")
    if missing:
        print("placeholders left (fill them from the rules file or the user, never by guessing): " + ", ".join(missing))
    labels = sorted(set(re.findall(r"<[A-Z][A-Z0-9_']*>", text)))
    if labels:
        print("working labels left for substitute.py on the user's computer: " + ", ".join(labels))
    return 0


if __name__ == "__main__":
    sys.exit(main())
