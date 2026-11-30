#!/usr/bin/env python3
"""Gate 2a: mechanical QC for a block format letter (.docx). Deterministic, no judgment calls.

Checks what is cheap to get wrong and costly to mail wrong: placeholders, working labels left for
substitute.py, the block elements in order with the right blank lines between them, the salutation
against the inside address, the close, the signature space, enclosures both ways, page setup, dashes,
paragraph length, and filler (references/standard.md).

Usage:  python3 qc_letter.py letter.docx [--encl-title "exact title"]... [--label]
  --encl-title  the actual title of each enclosure, in order. Each listed title must match it.
  --label       the rules file says to label assisted work. The footer must carry the line.
Exit 0 = clean (warnings allowed), 1 = defects found.
"""
import re
import sys

try:
    import docx
    from docx.shared import Pt
except ImportError:
    sys.exit("python-docx is required: pip install python-docx")

LABEL_LINE = "Drafted with AI assistance (Dolan AI). The author owns the words."
MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"
DATE = re.compile(rf"^(?:{MONTHS}) \d{{1,2}}, \d{{4}}$|^\[DATE\]$")
CLOSE = re.compile(r"^[A-Z][A-Za-z]*(?: [A-Za-z]+){0,3},?$")
SALUTE = ("Dear ", "Sir", "Madam", "To Whom", "Hello", "Hi ", "Greetings")
LABEL = re.compile(r"<[A-Z][A-Z0-9_']*>")
ENCL_LINE = re.compile(r"^Enclosures?(?::|\s*\(\d+\):?)?$")
COURTESY = ("Mr.", "Ms.", "Mrs.", "Miss", "Dr.", "Mx.", "Professor", "Prof.")
MENTION = re.compile(r"\b(enclos(ed|ure|ures|ing)|attached|attaching)\b")
FILLER = ["do not hesitate", "don't hesitate", "hope this letter finds you", "hope this finds you",
          "at your earliest convenience", "please be advised", "as per", "attached please find",
          "enclosed please find", "thank you in advance", "for all intents and purposes", "touch base",
          "value added", "thinking outside the box", "best practice", "i am writing this letter to"]
# British forms, spelled in pieces so the plugin's own spelling check does not read them as prose
BRITISH = [a + b for a, b in (("colo", "ur"), ("organi", "sation"), ("organi", "se"), ("cent", "re"), ("recogni", "se"),
           ("behavio", "ur"), ("favo", "ur"), ("licen", "ce"), ("catalo", "gue"), ("labe", "lled"), ("che", "que"),
           ("program", "me"))]
FAIL, WARN = [], []


def blanks(P, i, j):
    """Count of blank paragraphs strictly between index i and index j."""
    return sum(1 for k in range(i + 1, j) if not P[k].strip())


def next_text(P, i):
    return next((k for k in range(i + 1, len(P)) if P[k].strip()), None)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    path = sys.argv[1]
    titles, want_label = [], False
    a = sys.argv[2:]
    while a:
        if a[0] == "--encl-title" and len(a) > 1:
            titles.append(a[1])
            a = a[2:]
        elif a[0] == "--label":
            want_label = True
            a = a[1:]
        else:
            a = a[1:]

    d = docx.Document(path)
    paras = d.paragraphs
    P = [p.text.rstrip() for p in paras]
    sec = d.sections[0]
    head_text = "\n".join(p.text for p in sec.header.paragraphs)
    foot_text = "\n".join(p.text for p in sec.footer.paragraphs + sec.first_page_footer.paragraphs)
    alltext = "\n".join(P) + "\n" + head_text

    # ---- 0. placeholders and working labels -----------------------------------
    for x in sorted(set(re.findall(r"\[[A-Z][A-Z ]+\]", alltext))):
        FAIL.append(f"placeholder {x} left in the letter. Fill it from the rules file or ask the user, never guess")
    for x in sorted(set(re.findall(r"<[^<>\s][^<>]*>", alltext)) - set(LABEL.findall(alltext))):
        FAIL.append(f"label {x} is not capitals, digits, and underscores inside angle brackets. substitute.py will not find it")
    for x in sorted(set(LABEL.findall(alltext))):
        WARN.append(f"working label {x} left. Run privacy-check/scripts/substitute.py on your own computer as the last step")

    head_end = next((i for i, x in enumerate(P) if x.startswith(SALUTE)), 0)
    for x in sorted(set(re.findall(r"\[[^\]]+\]", "\n".join(P[:head_end + 1]) + "\n" + head_text))):
        if not re.fullmatch(r"\[[A-Z][A-Z ]+\]", x):
            FAIL.append(f"bracketed text {x} in the heading. A placeholder never ships")

    # ---- 1. page setup ----------------------------------------------------------
    st = d.styles["Normal"]
    if st.font.name != "Times New Roman" or (st.font.size and st.font.size != Pt(12)):
        FAIL.append("body font is not Times New Roman 12")
    for side in ("top_margin", "bottom_margin", "left_margin", "right_margin"):
        v = getattr(sec, side)
        if v is not None and abs(v.inches - 1.0) > 0.01:
            FAIL.append(f"{side.replace('_', ' ')} is {v.inches:.2f} inch. The standard is one inch. Cut words, never margins")
    ls = st.paragraph_format.line_spacing
    if not (hasattr(ls, "pt") and abs(ls.pt - 13.8) < 0.05):
        FAIL.append("line spacing is not pinned at 13.8 pt on the Normal style")
    for i, p in enumerate(paras):
        f = p.paragraph_format
        bullet = p.text.startswith("•")
        if not bullet and ((f.first_line_indent and f.first_line_indent.pt > 0.5) or (f.left_indent and f.left_indent.pt > 0.5)):
            FAIL.append(f"paragraph {i + 1} is indented. Block format starts every line at the left margin: {p.text[:40]!r}")
        if f.line_spacing is not None and hasattr(f.line_spacing, "pt") and abs(f.line_spacing.pt - 13.8) > 0.05:
            FAIL.append(f"paragraph {i + 1} line spacing is {f.line_spacing.pt:.1f} pt, not 13.8")

    # ---- 2. heading -------------------------------------------------------------
    di = next((i for i, t in enumerate(P) if DATE.match(t.strip())), None)
    if di is None:
        FAIL.append("no date line written out as Month D, YYYY")
        di = 0
    else:
        above = [t for t in P[:di] if t.strip()]
        if not above:
            WARN.append("no return address above the date. Correct only when the letter prints on letterhead")
        elif blanks(P, max(i for i in range(di) if P[i].strip()), di):
            FAIL.append("a blank line sits between the return address and the date. The date goes on the next line")
    ri = next_text(P, di)
    if ri is None or blanks(P, di, ri) != 1:
        FAIL.append("the inside address is not on the second line below the date")
    si = next((i for i in range(di + 1, len(P)) if P[i].startswith(SALUTE)), None)
    if si is None:
        FAIL.append("no salutation found")
        return report(path, 0)
    recipient = []
    k = ri if ri is not None else si
    while k is not None and k < si and P[k].strip():
        recipient.append(P[k])
        k += 1
    # attention and subject, each on the second line below the element before
    last = k - 1
    for n in range(k, si):
        if P[n].strip():
            if blanks(P, last, n) != 1:
                FAIL.append(f"{P[n][:30]!r} is not on the second line below the element above it")
            last = n
    prev = max(i for i in range(si) if P[i].strip())
    if blanks(P, prev, si) != 1:
        FAIL.append("the salutation is not on the second line below the element above it")
    sal = P[si].strip()
    if sal.startswith(("Hello", "Hi ", "Greetings")):
        FAIL.append(f"salutation {sal!r} is informal. A formal letter opens with Dear and the name in the inside address")
    if sal.startswith("To Whom"):
        FAIL.append("salutation 'To Whom It May Concern' is out of date. Find the name, or use 'Dear Sir or Madam:' only when that is not possible")
    elif recipient:
        r0 = recipient[0]
        labels = LABEL.findall(r0)
        if labels:
            ok = any(lb in sal for lb in labels) or "<LAST>" in sal
        elif sal.startswith(("Dear Sir or Madam", "Dear Sirs and Madams")):
            ok = True
            WARN.append("salutation 'Dear Sir or Madam' is for when the name cannot be found")
        else:
            words = r0.replace(",", " ").split()
            title = words[0] if words and words[0] in COURTESY else ""
            names = [w for w in words if w not in COURTESY and not re.fullmatch(r"(Jr|Sr|II|III|IV|Ph\.?D)\.?", w)]
            ok = bool(names) and names[-1] in sal and (not title or title in sal)
        if not ok:
            FAIL.append(f"salutation does not use the name in the inside address: {sal!r} against {r0!r}")
    bi = next_text(P, si)
    if bi is None or blanks(P, si, bi) != 1:
        FAIL.append("the body does not start on the second line below the salutation")

    # ---- 3. close and signature space ---------------------------------------------
    ei = next((i for i in range(si + 1, len(P)) if ENCL_LINE.match(P[i].strip())), None)
    cc = next((i for i in range(si + 1, len(P)) if P[i].startswith("cc:")), None)
    stop = min(x for x in (ei, cc, len(P)) if x is not None)
    ci = None
    for i in range(stop - 1, si, -1):
        t = P[i].strip()
        n = next_text(P, i)
        if t and CLOSE.match(t) and n is not None and n < stop and blanks(P, i, n) >= 1:
            ci = i
            break
    if ci is None:
        FAIL.append("no close found (for example 'Sincerely,') with the typed name below it")
    else:
        close = P[ci].strip()
        if any(w[0].isupper() for w in close.rstrip(",").split()[1:]):
            FAIL.append(f"close {close!r}: capitalize only its first word")
        colon, comma = sal.endswith(":"), close.endswith(",")
        if sal.endswith(","):
            FAIL.append("salutation ends in a comma. A business letter salutation ends in a colon")
        elif colon != comma:
            FAIL.append("open punctuation is allowed only as a pair: a colon after the salutation goes with a comma after the close")
        ni = next_text(P, ci)
        gap = blanks(P, ci, ni)
        if gap != 4:
            FAIL.append(f"the typed name is not on the fifth line below the close ({gap} blank lines, the standard is four). "
                        "Cut words to fit a page, never the signature space")
        lb = max(i for i in range(ci) if P[i].strip())
        if blanks(P, lb, ci) != 1:
            FAIL.append("the close is not on the second line below the last line of the body")
        if ni is not None and (re.match(r"^(Mr|Ms|Mrs|Miss|Mx|Dr)\.? ", P[ni]) or re.search(r",?\s(Ph\.?\s?D\.?|Esq\.?)$", P[ni])):
            FAIL.append("courtesy title or degree in the signature block")
        for k in range(ni or ci, stop):
            if "[" in P[k] and not re.search(r"\[[A-Z][A-Z ]+\]", P[k]):
                FAIL.append(f"bracketed text in the signature block: {P[k]!r}. A placeholder never ships")

    # ---- 4. body ------------------------------------------------------------------------
    body_end = ci if ci is not None else stop
    groups, cur, run = [], [], 0
    for t in P[(bi or si + 1):body_end]:
        if t.strip():
            if run > 1 and groups:
                FAIL.append(f"{run} blank lines before body paragraph {len(groups) + 1}. The standard is one")
            run = 0
            cur.append(t)
        else:
            run += 1
            if cur:
                groups.append(" ".join(cur))
                cur = []
    if cur:
        groups.append(" ".join(cur))
    body = "\n".join(groups)
    for n, g in enumerate(groups, start=1):
        w = len(g.split())
        if w > 250:
            FAIL.append(f"body paragraph {n} is {w} words, over 250. Split it")
        elif w > 150:
            WARN.append(f"body paragraph {n} is {w} words, over 150")
        for s in re.split(r"(?<=[.!?])\s+", g):
            if len(s.split()) > 40:
                WARN.append(f"body paragraph {n} has a sentence of {len(s.split())} words, over 40: {s[:50]!r}")
    low = body.lower()
    for f in FILLER:
        if f in low:
            WARN.append(f"filler phrase {f!r}. Cut it or say the thing plainly")

    # ---- 5. enclosures ----------------------------------------------------------------
    listed = []
    if ei is not None:
        if ci is not None and blanks(P, max(i for i in range(ei) if P[i].strip()), ei) != 1:
            FAIL.append("the enclosure line is not on the second line below the signature block")
        k = ei + 1
        while k < len(P) and P[k].strip() and not P[k].startswith("cc:"):
            listed.append(P[k].strip())
            k += 1
        m = re.match(r"^Enclosures \((\d+)\)", P[ei])
        if m and listed and int(m.group(1)) != len(listed):
            FAIL.append(f"'Enclosures ({m.group(1)})' does not match the {len(listed)} titles listed")
        if not MENTION.search(low):
            WARN.append("enclosures are listed but the body never mentions them")
        if titles and len(titles) != len(listed):
            FAIL.append(f"{len(listed)} enclosures listed and {len(titles)} --encl-title values given. Give one per enclosure, read from the document")
    elif MENTION.search(low):
        FAIL.append("the body mentions an enclosure or an attachment and no enclosure line is listed")
    for n, want in enumerate(titles, start=1):
        got = listed[n - 1] if n <= len(listed) else None
        if got is None:
            FAIL.append(f"enclosure ({n}) was given on the command line but is not listed in the letter")
        elif got != want.strip():
            FAIL.append(f"enclosure ({n}) title mismatch. Listed {got!r}, actual {want!r}")
    if cc is not None and blanks(P, max(i for i in range(cc) if P[i].strip()), cc) != 1:
        FAIL.append("the cc line is not on the second line below the element above it")

    # ---- 6. typography and label ----------------------------------------------------
    for i, t in enumerate(P + head_text.splitlines() + foot_text.splitlines()):
        if "—" in t or "–" in t or re.search(r"\s-\s|--", t):
            FAIL.append(f"dash in line {i + 1}. Rewrite the sentence, do not swap in a colon: {t[:50]!r}")
        if re.search(r"[a-z.,]  +[A-Za-z]", t):
            WARN.append(f"double space in paragraph {i + 1}. The standard uses one space after a period")
    for b in BRITISH:
        if re.search(rf"\b{b}\b", low):
            WARN.append(f"British spelling {b!r}")
    if want_label and LABEL_LINE not in foot_text:
        FAIL.append("--label given and the assisted work line is missing from the footer. Rebuild with \"label\": true")
    return report(path, len(groups))


def report(path, n):
    print(f"QC: {path}")
    print(f"  body paragraphs: {n}")
    for m in WARN:
        print(f"  WARN  {m}")
    for m in FAIL:
        print(f"  FAIL  {m}")
    if not FAIL and not WARN:
        print("  clean")
    print(f"  -> {len(FAIL)} failures, {len(WARN)} warnings")
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
