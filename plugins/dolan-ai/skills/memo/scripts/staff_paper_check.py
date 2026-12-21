#!/usr/bin/env python3
"""Check a Marine staff paper against MCTP 3-30A (28 Jul 2020), chapter 3 and appendices A, B, C, and E.

The kind is read from the caption, as the appendices print it:
  POSITION/DECISION PAPER   Appendix A, page 3-1
  POINT PAPER               Appendix B, page 3-2
  TALKING PAPER             Appendix C, page 3-2
  INFORMATION PAPER         Appendix E, pages 3-2 and 3-3
A MEMORANDUM FOR THE RECORD (Appendix D) is built and checked by naval-letter, and fails here with that pointer.

Every FAIL and WARN line ends with a source ID. references/staff-papers.md quotes the publication's words for
each ID. IDs starting SP-X are the tool's own rules, and that file says why.

It fails a missing caption, a marking other than UNCLASSIFIED (hand to privacy-check), a missing heading code
or date, a missing subject, a part the appendix prints and the paper lacks, a position/decision paper whose
Purpose has no BLUF, a major point of more than one sentence, a missing or incomplete decision block, a talking
paper that points to backup material, an information paper that refers to an enclosure, a position/decision or
information paper past two pages, and a dash. It warns past one page, on a long point paper sentence, on an
acronym never spelled out, on an information paper with no tick and bullet, an address, or a signature block,
and on a name shaped pair.

Usage:  python3 staff_paper_check.py paper.txt [--final]
  --final   the last check before sending: a placeholder date or an open question left fails.
Exit 0 = passes (warnings allowed). 1 = a failure.
"""
import re
import sys

KINDS = [
    (re.compile(r"^(?:POSITION\s*/\s*DECISION|POSITION|DECISION)\s+PAPER$"), "position/decision paper", "Appendix A"),
    (re.compile(r"^POINT\s+PAPER$"), "point paper", "Appendix B"),
    (re.compile(r"^TALKING\s+PAPER$"), "talking paper", "Appendix C"),
    (re.compile(r"^INFORMATION\s+PAPER$"), "information paper", "Appendix E"),
]
MFR = re.compile(r"^MEMORANDUM\s+FOR\s+(?:THE\s+)?RECORD$")
MARKING = re.compile(r"^(?:UNCLASSIFIED|CUI|CONTROLLED|FOUO|FOR OFFICIAL USE ONLY|CONFIDENTIAL|SECRET|TOP SECRET)(?:\s*//.*)?$")
PORTION = re.compile(r"\((?:C|S|TS|CUI|FOUO|U//FOUO|S//NF|C//REL[^)]*)\)")
CLASS_LINE = re.compile(r"^(?:Classified by|Derived From|Declassify On)\b[^:_]*:?\s*([^_\s].*)$", re.I)
MON3 = "Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec"
MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"
DATE = re.compile(r"\b\d{1,2}\s+(?:" + MON3 + r")\s+\d{2}\b|\b\d{1,2}\s+(?:" + MONTHS + r")\s+\d{4}\b|\b(?:" + MONTHS + r")\s+\d{1,2},\s+\d{4}\b")
DATE_PH = re.compile(r"<DATE>|\(Date\)|\bDD\s+MMM?\s+YY\b", re.I)
SUBJ = re.compile(r"^(?:\(U\)\s*)?(?:Subj|Subject)\s*:\s*(.*)$", re.I)
WPP = 550   # words to a single spaced page, an estimate [SP-X2]
DASH = re.compile(r"[\u2014\u2013]|\s--\s|\w--\w|\s-\s")
ACRONYM = re.compile(r"\b[A-Z]{2,6}\b")
ACRONYM_OK = {"BLUF", "UNCLASSIFIED", "OPEN", "QUESTIONS", "CONFIRM", "AUTHOR", "APPROVER", "PERSON", "EXT", "DATE", "PHONE", "EMAIL"}
SENT = re.compile(r"(?<=[.!?])\s+(?=[A-Z(])")
WORDS_OK = set("""
january february march april may june july august september october november december monday tuesday wednesday thursday
friday saturday sunday commanding executive officer officers chief chiefs operations supply admin administration staff
sergeant major first gunnery master company battalion commander deputy general chief of the a an and to in on at by for
range control motor transport other views key points major purpose discussion recommendation background approval action
prepared approved decision subject trouble area unit duty fiscal year comptroller warehouse leave routing team section shop
division branch office program logistics training plans intelligence communications medical legal safety facilities
headquarters marine marines corps navy naval united states starting average requests transportation thursday's fleet
lease if when after before this that these those new old weekend weekends good morning
""".split())
NAME_PAIR = re.compile(r"\b([A-Z][a-z]+)(?:'s)?\s+([A-Z][a-z]{2,})(?:'s)?\b")


def words(t):
    return re.findall(r"[A-Za-z0-9$][\w$,.'/-]*", t)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    final = "--final" in sys.argv
    if not args:
        print(__doc__)
        return 2
    raw = open(args[0], encoding="utf-8").read()
    fails, warns = [], []

    def F(msg, sid):
        fails.append(f"{msg} [{sid}]")

    def W(msg, sid):
        warns.append(f"{msg} [{sid}]")

    text, _, open_q = raw.partition("OPEN QUESTIONS")
    lines = text.splitlines()
    strip = [l.strip() for l in lines]
    nonblank = [s for s in strip if s]

    # Caption
    cap_i, kind, app = None, None, None
    for i, s in enumerate(strip):
        if MFR.match(s.upper()):
            print("staff_paper_check: memorandum for the record")
            print("  FAIL  a memorandum for the record is not one of the four staff papers this tool builds. naval-letter builds and checks it, to SECNAV M-5216.5 and MCTP 3-30A Appendix D [SP-D1]")
            print("-> FAIL 1")
            return 1
        for rx, k, a in KINDS:
            if rx.match(s.upper()) and s == s.upper():
                cap_i, kind, app = i, k, a
                break
        if kind:
            break
    if not kind:
        print("staff_paper_check: no caption")
        print("  FAIL  no caption. Write one of the four as its own line in capitals: POSITION/DECISION PAPER, POINT PAPER, TALKING PAPER, or INFORMATION PAPER [SP-2]")
        print("-> FAIL 1")
        return 1

    # Markings: unclassified only [SP-X1]
    marks = [s for s in strip if s and MARKING.match(s.upper()) and s == s.upper()]
    other = [m for m in marks if m.upper() != "UNCLASSIFIED"]
    if other or PORTION.search(text) or any(CLASS_LINE.match(s) for s in strip):
        what = other[0] if other else "a classification portion mark or line"
        F(f"marked {what}. A marked paper stays out of a personal account: stop, do not repeat it, and run privacy-check's Marine card", "SP-X1")
    need_marks = kind in ("position/decision paper", "talking paper", "information paper")
    mark_id = "SP-PD2" if kind == "position/decision paper" else "SP-C8"
    if need_marks and not other:
        if not nonblank or nonblank[0].upper() != "UNCLASSIFIED":
            F(f"no marking at the top. {app} prints the classification at the top: write UNCLASSIFIED once confirmed", mark_id)
        if not nonblank or nonblank[-1].upper() != "UNCLASSIFIED":
            F(f"no marking at the bottom. {app} prints the classification at the bottom of the page: write UNCLASSIFIED", "SP-C8")

    # Heading: office code and date above the caption [SP-H]
    head = [s for s in strip[:cap_i] if s and not MARKING.match(s.upper())]
    has_date = any(DATE.search(s) for s in head)
    has_ph = any(DATE_PH.search(s) for s in head)
    if not has_date and not has_ph:
        F("no date in the heading above the caption. The appendices print the code and date at the upper right", "SP-H")
    if has_ph and not has_date:
        if final:
            F("the date is still a placeholder. Put in the day of dispatch before sending", "SP-X6")
        else:
            W("the date is a placeholder. It fails --final", "SP-X6")
    codes = [s for s in head if not DATE.search(s) and not DATE_PH.search(s)]
    if not codes:
        F("no office code in the heading above the caption, such as S-4 or the section's code", "SP-H")

    body = strip[cap_i + 1:]
    body_text = "\n".join(lines[cap_i + 1:])

    # Subject
    subj = next((SUBJ.match(s).group(1).strip() for s in body if SUBJ.match(s)), None)
    subj_id = {"position/decision paper": "SP-PD2", "point paper": "SP-B0", "talking paper": "SP-C2", "information paper": "SP-IP1"}[kind]
    if subj is None:
        F("no subject line. Write Subj: or Subject: after the caption", subj_id)
    elif kind in ("point paper", "talking paper") and len(words(subj)) < 4:
        F(f"the subject '{subj}' is too brief to file. State it briefly but in enough detail for filing and reference", subj_id)

    def para(rx):
        for i, s in enumerate(body):
            if re.match(rx, s, re.I):
                return i
        return None

    def section(start_rx, end_rxs):
        i = para(start_rx)
        if i is None:
            return None
        out = []
        for s in body[i:]:
            if out and any(re.match(e, s, re.I) for e in end_rxs):
                break
            out.append(s)
        return out

    def has_line(rx):
        return any(re.match(rx, s, re.I) for s in body)

    n_words = len(words("\n".join(s for s in body if not MARKING.match(s.upper()))))

    if kind == "position/decision paper":
        parts = [(r"^1\.\s*Purpose\b", "1. Purpose", "SP-A1"), (r"^2\.\s*Major Points\b", "2. Major Points", "SP-A2"),
                 (r"^3\.\s*Discussion\b", "3. Discussion", "SP-A3"), (r"^4\.\s*Recommendations?\b", "4. Recommendation", "SP-A4")]
        for rx, name, sid in parts:
            if para(rx) is None:
                F(f"no '{name}' paragraph. Appendix A prints Purpose, Major Points, Discussion, and Recommendation", sid)
        pur = section(r"^1\.\s*Purpose\b", [r"^2\.\s"])
        if pur is not None and "BLUF" not in " ".join(pur):
            F("the Purpose does not open with the BLUF: who the paper is for and why", "SP-A1")
        mp = section(r"^2\.\s*Major Points\b", [r"^3\.\s"])
        if mp:
            points, cur = [], None
            for s in mp[1:]:
                m = re.match(r"^([a-z])\.\s+(.*)$", s)
                if m:
                    cur = [m.group(2)]
                    points.append(cur)
                elif s and cur is not None:
                    cur.append(s)
            for p in points:
                t = " ".join(p).strip()
                if len([x for x in SENT.split(t) if x.strip()]) > 1:
                    F(f"the major point '{t[:60]}' is more than one sentence. State each point in one sentence", "SP-A2A")
        block = [x.lower() for x in body if re.search(r"(?i)\b(?:dis)?approved?\b", x) and not re.match(r"(?i)^(?:\d\.|approved by|prepared by)", x)
                 and (re.search(r"_{3,}", x) or re.search(r"(?i)\bapprove\b.*\bdisapprove\b|^(?:decision|approved?|disapproved?)\s*:", x))]
        dec_t = " ".join(block)
        if not block:
            F("no decision block for the decision to be recorded. Add Approve, Disapprove, and Date", "SP-PD4")
        else:
            for w in ("disapprove", "date"):
                if not re.search(r"\b" + w + r"\b", dec_t):
                    F(f"the decision block has no {w.capitalize()}", "SP-PD4")
        if not has_line(r"^Prepared by\b"):
            F("no 'Prepared by' line at the bottom", "SP-A3F")
        if not has_line(r"^Approved by\b"):
            F("no 'Approved by' line at the bottom", "SP-A3F")
        if not re.search(r"(?i)\bviews?\b|not applicable|\bpositions? of\b|\bconcurs?\b|\bnonconcurs?\b", body_text):
            W("no other staff or agency views. Address them, or state Not Applicable", "SP-PD3")
        scan = [s for s in body if s and s != s.upper() and not SUBJ.match(s)]
        found = []
        for s in scan:
            for a in ACRONYM.findall(s):
                if a not in ACRONYM_OK and not re.search(r"\(" + a + r"\)", text) and a not in found:
                    found.append(a)
        if found:
            W(f"acronym never spelled out: {', '.join(found)}. Identify all acronyms on first use", "SP-A3C")
        if n_words > 2 * WPP:
            F(f"about {n_words} words, past two pages. Do not exceed two pages: attach tabs with supporting documents", "SP-A3E")
        elif n_words > WPP:
            W(f"about {n_words} words, past one page. Limit to one page unless the issue is complex", "SP-A3E")

    if kind == "point paper":
        if not has_line(r"^To\s*:"):
            F("no 'To:' line. Appendix B prints the addressee by billet", "SP-B0")
        if para(r"^1\.\s*BACKGROUND\b") is None:
            F("no '1. BACKGROUND' paragraph: what has gone on before", "SP-B1")
        if para(r"^2\.\s*DISCUSSION\b") is None:
            F("no '2. DISCUSSION' paragraph: the salient points, with references cited", "SP-B2")
        rec = para(r"^3\.\s*RECOMMENDATIONS?\b")
        if rec is None and para(r"^3\.\s*SUMMARY\b") is None:
            F("no '3. RECOMMENDATION' paragraph (or SUMMARY when the paper asks for nothing)", "SP-B3")
        if not has_line(r"^Prepared by\b"):
            F("no 'Prepared by' block", "SP-B4")
        if rec is not None and not re.search(r"(?im)^\s*(?:Prepared by:.*)?Approved by\b", body_text):
            F("no 'Approved by' block for the approving authority", "SP-B4")
        long_s = []
        for s in body:
            for x in SENT.split(re.sub(r"^\d\.\s*[A-Z]+\.?\s*|^[a-z]\.\s*", "", s)):
                if len(words(x)) > 25:
                    long_s.append(x)
        if long_s:
            W(f"{len(long_s)} sentence(s) past 25 words, such as '{long_s[0][:50]}'. Write in a brief, telegraphic style", "SP-X3")
        if n_words > WPP:
            W(f"about {n_words} words, past one page. A point paper usually does not exceed one page", "SP-PP1")

    if kind == "talking paper":
        for rx, name, sid in ((r"^(?:\(U\)\s*)?FOR USE BY\b", "FOR USE BY (a title)", "SP-C1"),
                              (r"^(?:\(U\)\s*)?BACKGROUND\b", "BACKGROUND", "SP-C3"),
                              (r"^(?:\(U\)\s*)?DISCUSSION\b", "DISCUSSION", "SP-C4"),
                              (r"^(?:\(U\)\s*)?RECOMMENDATIONS?\b", "RECOMMENDATION", "SP-C5"),
                              (r"^(?:\(U\)\s*)?APPROVAL\b", "APPROVAL block", "SP-C6"),
                              (r"^(?:\(U\)\s*)?ACTION OFFICER\b", "ACTION OFFICER", "SP-C7")):
            if not has_line(rx):
                F(f"no {name}. Appendix C prints it as a labeled part", sid)
        if re.search(r"(?i)\b(?:see|refer to|per)\s+(?:the\s+)?(?:attached|enclosed|enclosure|attachment|tab|slides?|backup|annex|read ?ahead)\b|\battached slides\b|\bbackup (?:material|slides?)\b", body_text):
            F("points the reader to backup material. A talking paper should stand by itself without reference to backup material", "SP-TP1")

    if kind == "information paper":
        if para(r"^1\.\s*Purpose\b") is None:
            F("no '1. Purpose' paragraph: why the information is being provided", "SP-E1")
        kp = section(r"^2\.\s*Key Points\b", [r"^Prepared by\b"])
        if kp is None:
            F("no '2. Key Points' paragraph", "SP-E2")
        if not any(re.match(r"^[-\u2022*]\s+\S", s) for s in (kp or body)):
            W("the key points are not in tick and bullet. Tick and bullet format is preferred", "SP-E2")
        if re.search(r"(?i)\benclos(?:ure|ed)\b|\bencl\b", body_text):
            F("refers to an enclosure. Information papers will not refer to enclosures except for tabs containing data or charts", "SP-IP2")
        if has_line(r"^(?:To|MEMORANDUM FOR|FOR)\s*:"):
            W("an address line. An information paper does not require an address", "SP-IP3")
        if re.search(r"(?im)^\s*(?:very respectfully|respectfully|sincerely|/s/)\b", body_text):
            W("a signature block. An information paper does not require a signature block", "SP-IP3")
        if not has_line(r"^Prepared by\b"):
            W("no 'Prepared by' line. Appendix E prints the preparer, section, and phone", "SP-E6")
        if n_words > 2 * WPP:
            F(f"about {n_words} words, past two pages. Two pages is the maximum", "SP-E4")
        elif n_words > WPP:
            W(f"about {n_words} words, past one page. A length of one page is preferred", "SP-E4")

    # House rules
    for s in body:
        if DASH.search(re.sub(r"^\s*-\s", "", s)) and not re.match(r"^[_\s-]+$", s):
            F(f"a dash in '{s[:50]}'. Use a period, a comma, or a colon", "SP-X5")
            break
    pairs = []
    for s in body:
        if not s or s == s.upper() or SUBJ.match(s) or re.search(r"(?i)\bdisapprove|_{3,}", s):
            continue
        for a, b in NAME_PAIR.findall(s):
            if a.lower() not in WORDS_OK and b.lower() not in WORDS_OK:
                pairs.append(f"{a} {b}")
    if pairs:
        W(f"possible name: {', '.join(dict.fromkeys(pairs))}. Another person is a billet or a label, never a name", "SP-X4")
    if final and re.search(r"\[CONFIRM", open_q + text):
        F("an open question is still in the file. Close it and delete the OPEN QUESTIONS part before sending", "SP-X10")

    print(f"staff_paper_check: {kind} (MCTP 3-30A {app}), about {n_words} words")
    for f in fails:
        print(f"  FAIL  {f}")
    for w in warns:
        print(f"  WARN  {w}")
    print(f"-> {'FAIL ' + str(len(fails)) if fails else 'PASS'}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
