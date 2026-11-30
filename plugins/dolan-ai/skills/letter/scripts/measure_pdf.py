#!/usr/bin/env python3
"""Gate 2b: measure the rendered PDF of a block format letter. Never eyeball line pitch.

The standard counts lines on a 13.8 pt pitch (references/standard.md). This script reads every text
baseline with pypdf, groups them into lines, and checks:

  1. every vertical gap between consecutive lines on a page is a whole number of 13.8 pt lines
  2. every line starts at the left margin (x 72), block format
  3. the named gaps: return address to date 13.8, date to inside address 27.6, inside address (or
     attention, or subject) to the next element 27.6, salutation to body 27.6, last body line to the
     close 27.6, close to typed name 69.0, signature block to the enclosure line 27.6
  4. pages after the first open with the recipient, "Page n", and the date, 13.8 apart, and the body
     resumes 27.6 below the date
  5. the last page of a multi page letter carries at least two body lines above the close

Usage:  python3 measure_pdf.py letter.pdf
Exit 0 = every check within tolerance, 1 = a defect. Requires pypdf.
"""
import re
import sys

try:
    from pypdf import PdfReader
except ImportError:
    sys.exit("pypdf is required: pip install pypdf")

PITCH = 13.8
TOL = 0.9
LEFT = 72.0
FOOT_Y = 730.0      # below the one inch bottom margin: the footer and the assisted work line
MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"
DATE = re.compile(rf"^(?:{MONTHS}) \d{{1,2}}, \d{{4}}$|^\[DATE\]$")
CLOSE = re.compile(r"^[A-Z][a-z]+(?: [a-z]+)*,?$")


def page_lines(page):
    h = float(page.mediabox.height)
    chunks = []

    def visit(text, cm, tm, fd, fs):
        if not text.strip():
            return
        x = tm[4] * cm[0] + tm[5] * cm[2] + cm[4]
        y = tm[4] * cm[1] + tm[5] * cm[3] + cm[5]
        chunks.append((h - y, x, text))

    page.extract_text(visitor_text=visit)
    lines = []
    for y, x, t in sorted(chunks, key=lambda c: (round(c[0], 0), c[1])):
        if lines and abs(lines[-1]["y"] - y) < 1.0:
            lines[-1]["parts"].append((x, t))
        else:
            lines.append({"y": y, "parts": [(x, t)]})
    out = []
    for ln in lines:
        ln["parts"].sort()
        ln["x"] = ln["parts"][0][0]
        ln["text"] = re.sub(r"\s+", " ", "".join(t for _, t in ln["parts"])).strip()
        if ln["y"] > FOOT_Y or ln["text"].startswith("Drafted with"):
            continue
        out.append(ln)
    return out


def near(v, target, tol=TOL):
    return abs(v - target) <= tol


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    pdf = sys.argv[1]
    pages = [page_lines(p) for p in PdfReader(pdf).pages]
    fails, notes = [], []

    def check(label, got, want):
        (notes if near(got, want) else fails).append(f"{label}: {got:.1f} (target {want:.1f})")

    if not pages or not pages[0]:
        print(f"MEASURE: {pdf}  pages: {len(pages)}\n  FAIL  no text found on page 1\n  -> 1 failures")
        return 1

    for pno, L in enumerate(pages, start=1):
        for a, b in zip(L, L[1:]):
            gap = b["y"] - a["y"]
            k = round(gap / PITCH)
            if k == 0 or not near(gap, k * PITCH):
                fails.append(f"p{pno}: gap {gap:.1f} between {a['text'][:30]!r} and {b['text'][:30]!r} is not a whole number of 13.8 pt lines")
        off, in_bullet = [], False
        for ln in L:
            if ln["text"].startswith("\u2022"):
                in_bullet = True
            elif near(ln["x"], LEFT, 2.0):
                in_bullet = False
            if not near(ln["x"], LEFT, 2.0) and not (in_bullet and near(ln["x"], LEFT + 18, 2.0)):
                off.append(ln)
        for ln in off:
            fails.append(f"p{pno}: line starts at x={ln['x']:.1f}, not the left margin 72: {ln['text'][:40]!r}")
        if not off:
            notes.append(f"p{pno}: left edge 72 on every line (bullet text at 90)")

    P1 = pages[0]
    di = next((i for i, ln in enumerate(P1) if DATE.match(ln["text"])), None)
    si = None
    date_text = None
    if di is None:
        fails.append("p1: no date line written out as Month D, YYYY")
    else:
        date_text = P1[di]["text"]
        if di == 0:
            notes.append("p1: first line is the date (letterhead)")
        else:
            for a, b in zip(P1[:di], P1[1:di + 1]):
                check("p1: return address line to the next line", b["y"] - a["y"], PITCH)
        if di + 1 < len(P1):
            check("p1: date to inside address", P1[di + 1]["y"] - P1[di]["y"], 2 * PITCH)
        si = next((i for i in range(di + 1, len(P1)) if P1[i]["text"].startswith(("Dear ", "Sir", "Madam"))), None)
        if si is None:
            fails.append("p1: no salutation line found")
        else:
            j = di + 1
            while j < si and P1[j + 1]["y"] - P1[j]["y"] < PITCH + TOL:
                j += 1
            check("p1: inside address block to the next element", P1[j + 1]["y"] - P1[j]["y"], 2 * PITCH)
            check("p1: element above the salutation to the salutation", P1[si]["y"] - P1[si - 1]["y"], 2 * PITCH)
            if si + 1 < len(P1):
                check("p1: salutation to body", P1[si + 1]["y"] - P1[si]["y"], 2 * PITCH)

    LP = pages[-1]
    ci = next((i for i in range(len(LP) - 1, -1, -1) if CLOSE.match(LP[i]["text"])
               and i + 1 < len(LP) and LP[i + 1]["y"] - LP[i]["y"] > 3 * PITCH), None)
    if ci is None and any(ln["text"].startswith(("Enclosure", "cc:")) for ln in LP[:5]) and len(pages) > 1:
        fails.append("the enclosure or cc block stands alone on the last page. Cut words so it stays with the signature")
    elif ci is None:
        fails.append("no close found with a signature space below it on the last page")
    else:
        if ci > 0:
            check("last body line to close", LP[ci]["y"] - LP[ci - 1]["y"], 2 * PITCH)
        check("close to typed name", LP[ci + 1]["y"] - LP[ci]["y"], 5 * PITCH)
        ei = next((i for i in range(ci + 1, len(LP)) if LP[i]["text"].startswith("Enclosure")), None)
        if ei is not None:
            check("signature block to enclosure line", LP[ei]["y"] - LP[ei - 1]["y"], 2 * PITCH)
        cc = next((i for i in range(ci + 1, len(LP)) if LP[i]["text"].startswith("cc:")), None)
        if cc is not None:
            check("element above cc to cc", LP[cc]["y"] - LP[cc - 1]["y"], 2 * PITCH)
        if len(pages) > 1:
            n = max(0, ci - 3)                 # three header lines open a continuation page
            (notes if n >= 2 else fails).append(f"last page carries {n} body lines above the close (at least 2)")

    for pno, L in enumerate(pages, start=1):
        start = (si + 1 if (pno == 1 and di is not None and si is not None) else (3 if pno > 1 else len(L)))
        end = ci if (pno == len(pages) and ci is not None) else len(L)
        for a, b in zip(L[start:end], L[start + 1:end]):
            if b["y"] - a["y"] > 2 * PITCH + TOL:
                fails.append(f"p{pno}: {b['y'] - a['y']:.1f} between body lines {a['text'][:25]!r} and {b['text'][:25]!r}. The standard is one blank line (27.6)")

    first_recipient = None
    if di is not None and di + 1 < len(P1):
        first_recipient = P1[di + 1]["text"]
    for pno, L in enumerate(pages[1:], start=2):
        if len(L) < 4:
            fails.append(f"p{pno}: fewer than four lines on a continuation page")
            continue
        head_ok = (L[0]["text"] == first_recipient and L[1]["text"] == f"Page {pno}" and L[2]["text"] == date_text
                   and near(L[1]["y"] - L[0]["y"], PITCH) and near(L[2]["y"] - L[1]["y"], PITCH)
                   and near(L[0]["y"], P1[0]["y"], 2.0))
        (notes if head_ok else fails).append(
            f"p{pno}: header recipient, page, date" + ("" if head_ok else f" not found at the top margin: {[ln['text'][:25] for ln in L[:3]]}"))
        g = L[3]["y"] - L[2]["y"]
        hint = "" if near(g, 2 * PITCH) else ". A blank line carried to the top of the page. Change words so the page breaks elsewhere, never the spacing"
        (notes if near(g, 2 * PITCH) else fails).append(f"p{pno}: body resumes {g:.1f} below the date (target 27.6){hint}")

    print(f"MEASURE: {pdf}  pages: {len(pages)}")
    for n in notes:
        print(f"  ok    {n}")
    for f in fails:
        print(f"  FAIL  {f}")
    print(f"  -> {len(fails)} failures")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
