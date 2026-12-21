#!/usr/bin/env python3
"""Check a risk assessment sheet (the SKILL's template) against the tool's standard.

Usage:  python3 risk_check.py <sheet.md> [--override Overrides/risk-assessment.md] [--final]
Exit 0 = passes (warnings allowed). 1 = arithmetic, a broken trace, a missing part, or a flag that disagrees
with the residual levels. --final is the gate before the sheet goes to the signer: open CONFIRM marks and
unanswered permit questions fail.

Header and advice line: every header line, a count of people, the advice line above the first part.
Hazards: a numeric ID, a phase, a mechanism, who is harmed and how, a fact from the user (N), never a tool proposal,
ratings on the scales, initial and residual levels the matrix gives, a residual no worse than its initial, no
improvement without a control, no severity drop held only by a procedure, and gear alone never lowers the worst
severity. Ratings: a line per hazard with a reason for each rating and, when the residual moved, a residual
reason naming the control. Numbers: every number in a hazard, ratings line, or control appears in the header or
in a fact or source that line cites. No probability words unless a cited fact carries them. Controls: an ID, a
kind from the hierarchy, a role, a date (not TBD), a done flag, a basis, and no intention. Phases include setup
and teardown. The highest residual and sign off lines agree with the rows and the sign off table. The printed
matrix matches the one in use. The qualified person part cites a fact or asks. The emergency plan has its four
parts. A stop rule at Medium or High says anyone can stop. The checklist carries every control not done and the
rule for one not in place. A Signed part. Review by after the event and within 12 months. Names, dashes, and a
hazard lifted from the plugin's exemplar fail. With --override, `## Matrix`, `## Sign off`, and an optional
`## Levels` list (least first) in that file replace the defaults. An override's `## High risk cells` and
`## High risk sign off` (references/usmc-matrix.md carries MCO 5100.29C's) make a residual in those cells need that
sign off and a `## High-risk training` part. Dates may be written June 6, 2026 or 6 Jun 26.
"""
import calendar
import os
import re
import sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
EXEMPLAR = os.path.join(HERE, "..", "references", "exemplar.md")

DEFAULT_MATRIX = {
    "severe": {"unlikely": "medium", "possible": "high", "likely": "high"},
    "serious": {"unlikely": "low", "possible": "medium", "likely": "high"},
    "minor": {"unlikely": "low", "possible": "low", "likely": "medium"},
}
DEFAULT_SIGN = {"low": "the event lead", "medium": "the organization's approver", "high": "the organization's approver, in writing"}
VOCAB = {"very low": 0, "low": 1, "tolerable": 1, "acceptable": 1, "moderate": 2, "medium": 2, "significant": 3,
         "substantial": 3, "high": 3, "very high": 4, "critical": 4, "intolerable": 5, "extreme": 5}
KINDS = ["remove", "substitute", "separate", "procedure", "gear"]
HEADER = ["Event", "Date", "Location", "People", "Event lead", "Assessed by", "Review by", "Matrix"]
ADVICE = "not professional or legal safety advice"
INTENT_FIRST = r"^(?:brief\w*|remind\w*|ensure\w*|encourag\w*|emphasi\w*|stress\w*|tell\w*|ask\w*|advis\w*|announc\w*|urg\w*|request\w*)\b"
INTENT_ANY = r"\b(?:be careful|be aware|use caution|common sense|pay attention|stay alert|watch out|remind\w*|encourag\w*)\b"
PROB_WORDS = r"\b(?:percent|chance|odds|probability|in (?:ten|twenty|fifty|a hundred|hundred|a thousand|thousand))\b"
EMERGENCY_NUMBERS = {"911", "112", "999"}
VAGUE_WHO = {"everyone", "people", "all", "anyone", "everybody", "attendees", "all people"}
MONTHS = {m: i for i, m in enumerate(["january", "february", "march", "april", "may", "june", "july", "august",
                                      "september", "october", "november", "december"], 1)}
TRIGGERS = [
    ("food", r"\b(?:food|bake\w*|baked|cook\w*|snacks?|lemonade|fryers?)\b"),
    ("street", r"\b(?:street|road|traffic|crossing|parking lot)\b"),
    ("water", r"\b(?:creek|river|lake|pond|pool|swim\w*|beach|reservoir|boats?|kayaks?|canoes?)\b"),
    ("flame", r"\b(?:grill\w*|propane|open flame|fire pit|bonfire|fireworks?)\b"),
    ("power", r"\b(?:generators?|extension cords?)\b"),
    ("structures", r"\b(?:tents?|canopy|canopies|inflatables?|bounce house|trampolines?|climbing wall)\b"),
    ("alcohol", r"\b(?:alcohol|beer|wine)\b"),
    ("tools", r"\b(?:power tools?|chainsaws?|ladders?)\b"),
    ("animals", r"\b(?:animals?|horses?|hayrides?|petting zoo|dogs?)\b"),
    ("children", r"\b(?:children|kids|minors|under 18|students)\b"),
]
COURTESY = re.compile(r"\b(Mr|Ms|Mrs|Miss|Mx|Dr|Coach)\.?\s+[A-Z][a-z]+")
FIRST_NAMES = set("""
Aaron Abby Adam Aisha Alex Alice Amanda Amy Ana Andrea Andrew Angela Anna Anthony Ashley Ben Beth Bob Brian
Carlos Carol Chris Daniel Dave David Diana Dana Emily Emma Eric Greg Hannah Jake James Jamal Jane Jason
Jen Jenny Jessica Jim Joe John Jordan Jose Josh Juan Julia Karen Kate Kevin Kim Laura Lisa Maria Mary Matt
Megan Michael Mike Nicole Omar Paul Peter Priya Rachel Robert Ryan Sam Sara Sarah Steve Susan Tom Tony
""".split())
TAG = re.compile(r"\[?\b([NS]\d+)\b\]?")
CONFIRM = re.compile(r"\[CONFIRM:[^\]]*\]")
PROPOSED = re.compile(r"\[CONFIRM:\s*proposed", re.I)


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def section(text, title):
    m = re.search(r"^##\s+" + re.escape(title) + r"\b[^\n]*$(.*?)(?=^##\s|\Z)", text, re.M | re.S | re.I)
    return m.group(1) if m else None


def body_rows(block, header_first):
    """Every table row in the block except the header and the separator."""
    out = []
    for ln in (block or "").splitlines():
        if ln.strip().startswith("|"):
            c = cells(ln)
            if not c or all(re.fullmatch(r":?-+:?", x) for x in c) or c[0].lower() == header_first:
                continue
            out.append(c)
    return out


def parse_matrix(block):
    rows = [cells(ln) for ln in (block or "").splitlines() if ln.strip().startswith("|")]
    rows = [r for r in rows if not all(re.fullmatch(r":?-+:?", x) for x in r)]
    if len(rows) < 3:
        return None
    like = [x.lower() for x in rows[0][1:]]
    matrix = {}
    for r in rows[1:]:
        if len(r) == len(like) + 1:
            matrix[r[0].lower()] = {lk: v.lower() for lk, v in zip(like, r[1:])}
    return matrix or None


def orders(matrix, rank):
    """Severity worst first and likelihood least first, read from the levels, whatever order the table uses."""
    sev = sorted(matrix, key=lambda s: -sum(rank.get(v, 0) for v in matrix[s].values()))
    likes = list(next(iter(matrix.values())).keys())
    like = sorted(likes, key=lambda lk: sum(rank.get(matrix[s][lk], 0) for s in matrix))
    return sev, like


HIGH_RISK = {"cells": set(), "sign": None}


def load_override(path):
    text = open(path, encoding="utf-8").read()
    matrix = parse_matrix(section(text, "Matrix"))
    sign, levels = None, None
    sb = section(text, "Sign off")
    if sb:
        rows = [cells(ln) for ln in sb.splitlines() if ln.strip().startswith("|")]
        rows = [r for r in rows if len(r) >= 2 and not all(re.fullmatch(r":?-+:?", x) for x in r) and r[0].lower() not in ("highest residual", "level")]
        if rows:
            sign = {r[0].lower(): r[1] for r in rows}
    lb = section(text, "Levels")
    if lb:
        levels = [re.sub(r"^\s*[-*\d.]+\s*", "", ln).strip().lower() for ln in lb.splitlines() if ln.strip()]
    hrt_cells, hrt_sign = set(), None
    hb = section(text, "High risk cells")
    if hb:
        for ln in hb.splitlines():
            m = re.match(r"^\s*[-*]\s+(\w+)\s+(\w+)\s*$", ln)
            if m:
                hrt_cells.add((m.group(1).lower(), m.group(2).lower()))
    hs = section(text, "High risk sign off")
    if hs and hs.strip():
        hrt_sign = hs.strip().splitlines()[0].strip()
    HIGH_RISK.update(cells=hrt_cells, sign=hrt_sign)
    return matrix, sign, levels


def numbers(s):
    s = TAG.sub(" ", CONFIRM.sub(" ", s))
    s = re.sub(r"\bC\d+\b", " ", s)
    s = re.sub(r"\bhazards?\s+\d+(?:\s*(?:,|and)\s*\d+)*", " ", s, flags=re.I)
    return re.findall(r"\d+(?:\.\d+)?", s)


MON3 = {m[:3]: i for m, i in MONTHS.items()}
MON3["sept"] = 9


def parse_date(s, end_of_month=False):
    s = s.strip().lower()
    # Naval forms: 14 Jan 27, 14 January 2027
    m = re.match(r"(\d{1,2})\s+([a-z]+)\.?\s+(\d{4}|\d{2})\b", s)
    if m and (m.group(2) in MONTHS or m.group(2) in MON3):
        y = int(m.group(3)) + (2000 if len(m.group(3)) == 2 else 0)
        return date(y, MONTHS.get(m.group(2)) or MON3[m.group(2)], int(m.group(1)))
    m = re.match(r"([a-z]+)\.?\s+(\d{4})\b", s)
    if m and m.group(1) in MON3 and m.group(1) not in MONTHS:
        y, mo = int(m.group(2)), MON3[m.group(1)]
        return date(y, mo, calendar.monthrange(y, mo)[1] if end_of_month else 1)
    m = re.match(r"([a-z]+)\s+(\d{1,2})(?:\s*(?:to|and|through)\s*(?:[a-z]+\s+)?\d{1,2})?,\s*(\d{4})", s)
    if m and m.group(1) in MONTHS:
        return date(int(m.group(3)), MONTHS[m.group(1)], int(m.group(2)))
    m = re.match(r"([a-z]+)\s+(\d{4})", s)
    if m and m.group(1) in MONTHS:
        y, mo = int(m.group(2)), MONTHS[m.group(1)]
        return date(y, mo, calendar.monthrange(y, mo)[1] if end_of_month else 1)
    return None


def months_between(a, b):
    return (b.year - a.year) * 12 + (b.month - a.month)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    path = sys.argv[1]
    final = "--final" in sys.argv
    matrix, sign, rank = DEFAULT_MATRIX, DEFAULT_SIGN, dict(VOCAB)
    own_sign = False
    warns, fails = [], []
    if "--override" in sys.argv:
        m2, g2, l2 = load_override(sys.argv[sys.argv.index("--override") + 1])
        if l2:
            rank = {lv: i for i, lv in enumerate(l2, 1)}
        if m2:
            matrix = m2
        else:
            warns.append("the override file has no usable ## Matrix table. Using the default matrix")
        if g2:
            sign, own_sign = g2, True
    unknown = {v for row in matrix.values() for v in row.values() if v not in rank}
    if unknown:
        fails.append(f"level words not known ({', '.join(sorted(unknown))}). List the levels least first under ## Levels in the override file")
        for u in unknown:
            rank[u] = 0
    sevs, likes = orders(matrix, rank)
    text = open(path, encoding="utf-8").read()

    # Header and advice line
    head = text.split("\n## ", 1)[0]
    hv = {}
    for f in HEADER:
        m = re.search(r"^" + re.escape(f) + r":[ \t]*(.*)$", head, re.M)
        if not m or not m.group(1).strip():
            fails.append(f"header: no '{f}:' line")
        else:
            hv[f] = m.group(1).strip()
    if "People" in hv and not re.search(r"\d", hv["People"]):
        fails.append("header: the People line gives no count. Say how many, and of whom (OSHA 3885: the number exposed)")
    if ADVICE not in head.lower():
        fails.append(f"no line under the header saying the sheet is {ADVICE}, and that a qualified person or office decides where one is required")

    facts = section(text, "Facts")
    sources = section(text, "Sources") or ""
    if facts is None:
        fails.append("no ## Facts part. Every hazard and control traces to a numbered fact")
        facts = ""
    fact_text = {}
    for ln in (facts + "\n" + sources).splitlines():
        m = re.match(r"^\s*-\s*([NS]\d+):\s*(.*)$", ln)
        if m:
            fact_text[m.group(1)] = m.group(2)
    known = set(fact_text)
    head_nums = set(numbers(head))
    all_nums = head_nums | set(numbers(facts + "\n" + sources))

    def cited(s):
        return [t for t in TAG.findall(s) if t in known]

    def trace_numbers(where, s, cite_from=None, pool=None):
        """Every number in s appears in the header or in a fact or source that cite_from cites."""
        if pool is None:
            pool = set(head_nums)
            for t in cited(cite_from if cite_from is not None else s):
                pool |= set(numbers(fact_text[t]))
        for n in numbers(s):
            if n not in pool:
                pct = "%" if re.search(re.escape(n) + r"\s*%", s) else ""
                tail = " Never invent a likelihood number" if pct or re.search(re.escape(n) + r"\s+in\s+\d|\d+\s+in\s+" + re.escape(n), s) else ""
                fails.append(f"{where}: the number '{n}{pct}' is in no fact or source this line cites. Cite the fact that carries it or mark it [CONFIRM: ...].{tail}")

    def prob_words(where, s, cite_from=None):
        src = " ".join(fact_text[t] for t in cited(cite_from if cite_from is not None else s))
        for mm in re.finditer(PROB_WORDS, CONFIRM.sub(" ", s), re.I):
            if not re.search(re.escape(mm.group(0)), src, re.I):
                fails.append(f"{where}: '{mm.group(0)}' states a likelihood no cited fact gives. Never invent a likelihood number. Rate it in words with a reason")

    def resolve(where, s):
        for t in TAG.findall(s):
            if t not in known:
                fails.append(f"{where}: cites {t}, which is not listed under Facts or Sources")

    # Phases
    phases = re.sub(r"(?m)^\s*\d+\.\s", "", section(text, "Phases") or "")
    trace_numbers("Phases", phases, pool=all_nums)
    if not re.search(r"\bset ?up\b|\barrival\b", phases, re.I):
        fails.append("Phases: no setup phase. Setup and teardown are always phases (the nonroutine work)")
    if not re.search(r"\btear ?down\b|\bpack ?up\b|\bclose ?down\b", phases, re.I):
        fails.append("Phases: no teardown phase. Setup and teardown are always phases (the nonroutine work)")
    phase_words = {w.lower() for w in re.findall(r"^\s*([A-Za-z]+)", phases, re.M)}

    # Scales and summary
    sm = section(text, "Scales and matrix")
    if sm is None:
        warns.append("no ## Scales and matrix part. Print the scales and the matrix in use so the approver can check every level")
    else:
        pm = parse_matrix(sm)
        if pm is None:
            warns.append("the Scales and matrix part has no matrix table")
        elif pm != matrix:
            fails.append("the matrix printed in the sheet differs from the matrix in use (the default, or the override's). Print the matrix the levels come from")
    summ = section(text, "Summary for the approver")
    if summ is None or len(summ.strip()) < 30:
        warns.append("no ## Summary for the approver: the highest residual and the hazard that sets it, who signs, and what must be answered first")
    else:
        resolve("Summary for the approver", summ)
        trace_numbers("Summary for the approver", summ, pool=all_nums)

    # Hazards
    lifted = set()
    if os.path.exists(EXEMPLAR):
        for c in body_rows(open(EXEMPLAR, encoding="utf-8").read(), "#"):
            if len(c) >= 3 and re.fullmatch(r"\d+", c[0]):
                lifted.add(re.sub(r"\W+", " ", TAG.sub("", c[2])).strip().lower())
    hb = section(text, "Hazards")
    rows, residuals = {}, []
    hz_rows = body_rows(hb, "#")
    if not hz_rows:
        fails.append("no hazard rows (numbered rows in the Hazards table)")
    for c in hz_rows:
        if not re.fullmatch(r"\d+", c[0]):
            fails.append(f"hazard '{c[0]}': a hazard ID is a whole number. The checker cannot read this row")
            continue
        if len(c) < 11:
            fails.append(f"hazard {c[0]}: the row has {len(c)} columns, the table needs 11")
            continue
        n, phase, hazard, who, sev, like, init, ctl, rsev, rlike, resid = c[:11]
        tag = f"hazard {n}"
        rowtext = " | ".join(c[:11])
        if not phase:
            fails.append(f"{tag}: no phase")
        elif phase_words and phase.split()[0].lower() not in phase_words:
            warns.append(f"{tag}: phase '{phase}' is not one of the listed phases")
        bare = CONFIRM.sub("", TAG.sub("", hazard)).strip()
        if len(bare.split()) < 4:
            warns.append(f"{tag}: '{bare}' is a category, not a hazard. Name what happens, to whom, where, and when")
        if bare and re.sub(r"\W+", " ", bare).strip().lower() in lifted:
            fails.append(f"{tag}: lifted from the plugin's exemplar. Build the hazard from this event's facts")
        if not who:
            fails.append(f"{tag}: no one named under who might be harmed and how (HSE step 2)")
        elif who.strip().lower() in VAGUE_WHO or len(who.split()) < 3:
            warns.append(f"{tag}: '{who}' under who might be harmed. Name the group and how they are hurt")
        if PROPOSED.search(hazard + " " + who):
            fails.append(f"{tag}: a hazard the tool proposed. The user builds the sheet: ask the user a question that points at the gap, and only their answer, as a fact (N), goes on the sheet")
        elif not any(t.startswith("N") for t in cited(hazard + " " + who)):
            fails.append(f"{tag}: cites no fact from the user (N). Every hazard is the user's: ask the user, and their answer becomes a fact")
        resolve(tag, hazard + " " + who)
        trace_numbers(tag, phase + " " + hazard + " " + who, cite_from=rowtext)
        prob_words(tag, hazard + " " + who, cite_from=rowtext)
        ok = True
        for label, s, lk in (("initial", sev, like), ("residual", rsev, rlike)):
            if s.lower() not in matrix or lk.lower() not in likes:
                fails.append(f"{tag}: {label} rating '{s} {lk}' is not on the scales ({', '.join(sevs)} by {', '.join(likes)})")
                ok = False
        if not ok:
            continue
        li, lr = matrix[sev.lower()][like.lower()], matrix[rsev.lower()][rlike.lower()]
        if init.lower() != li:
            fails.append(f"{tag}: initial level says {init}. The matrix gives {li.capitalize()} for {sev} and {like}")
        if resid.lower() != lr:
            fails.append(f"{tag}: residual level says {resid}. The matrix gives {lr.capitalize()} for {rsev} and {rlike}")
        si, sr = sevs.index(sev.lower()), sevs.index(rsev.lower())
        ki, kr = likes.index(like.lower()), likes.index(rlike.lower())
        if rank.get(lr, 0) > rank.get(li, 0) or sr < si or kr > ki:
            fails.append(f"{tag}: residual ({rsev} {rlike}) is worse than initial ({sev} {like})")
        ids = re.findall(r"\bC\d+\b", ctl)
        improved = (sr, kr) != (si, ki)
        if improved and not ids:
            fails.append(f"{tag}: residual improved with no control listed")
        rows[n] = {"c": c, "ids": ids, "li": li, "lr": lr, "si": si, "sr": sr, "improved": improved}
        residuals.append((n, lr))

    # Ratings
    rb = section(text, "Ratings")
    if rb is None:
        fails.append("no ## Ratings part. Each rating carries one line of reason")
        rb = ""
    rlines = {}
    for ln in rb.splitlines():
        m = re.match(r"^\s*(\d+)\.\s+(.*)$", ln)
        if m:
            rlines[m.group(1)] = m.group(2)
    for n, r in rows.items():
        if n not in rlines:
            fails.append(f"no ratings line for hazard {n}")
            continue
        s = rlines[n]
        c = r["c"]
        if not re.search(r"\bseverity\b", s, re.I) or not re.search(r"\blikelihood\b", s, re.I):
            fails.append(f"ratings line {n}: give a reason for the severity and for the likelihood")
        if not TAG.search(s) and not CONFIRM.search(s):
            fails.append(f"ratings line {n} cites no fact or source. Cite one or mark it [CONFIRM: ...]")
        resolve(f"ratings line {n}", s)
        trace_numbers(f"ratings line {n}", s)
        prob_words(f"ratings line {n}", s)
        ms = re.search(r"\bseverity\s+(\w+)", s, re.I)
        ml = re.search(r"\blikelihood\s+(\w+)", s, re.I)
        if ms and ms.group(1).lower() in matrix and ms.group(1).lower() != c[4].lower():
            fails.append(f"ratings line {n}: says severity {ms.group(1)}, the row says {c[4]}")
        if ml and ml.group(1).lower() in likes and ml.group(1).lower() != c[5].lower():
            fails.append(f"ratings line {n}: says likelihood {ml.group(1)}, the row says {c[5]}")
        if r["improved"]:
            mr = re.search(r"\bresidual\s+(\w+)\s+(\w+)", s, re.I)
            if not mr:
                fails.append(f"ratings line {n}: the residual moved and the line gives no residual reason. Write 'Residual {c[8].lower()} {c[9].lower()}:' and the control that moved it")
            else:
                if (mr.group(1).lower(), mr.group(2).lower()) != (c[8].lower(), c[9].lower()):
                    fails.append(f"ratings line {n}: residual reason says {mr.group(1)} {mr.group(2)}, the row says {c[8]} {c[9]}")
                if not any(i in s[mr.start():] for i in r["ids"]):
                    fails.append(f"ratings line {n}: the residual reason names none of the row's controls ({', '.join(r['ids'])})")

    # Controls
    ctrls = {}
    for c in body_rows(section(text, "Controls"), "id"):
        if not re.fullmatch(r"C\d+", c[0]):
            fails.append(f"control '{c[0]}': a control ID is C and a number. The checker cannot read this row")
            continue
        if len(c) < 8:
            fails.append(f"{c[0]}: the row has {len(c)} columns, the table needs 8")
            continue
        cid, hz_ref, what, kind, who, when, done, basis = c[:8]
        ctrls[cid] = {"kind": kind.lower(), "done": done.lower()}
        rowtext = " | ".join(c[:8])
        for h in re.findall(r"\d+", hz_ref):
            if h not in rows:
                fails.append(f"{cid}: serves hazard {h}, which is not in the Hazards table")
        if kind.lower() not in KINDS:
            fails.append(f"{cid}: kind '{kind}' is not one of {', '.join(KINDS)} (the hierarchy of controls, OSHA 3885 page 21)")
        act = CONFIRM.sub("", what).strip()
        if re.search(INTENT_FIRST, act, re.I) or re.search(INTENT_ANY, act, re.I):
            fails.append(f"{cid}: '{act[:60]}' is an intention, not a control. Write the action the person takes, and when, that changes the rating")
        if not who:
            fails.append(f"{cid}: no who. Name the role that does it")
        if not when or re.fullmatch(r"(?i)tbd|tba|later|as needed|asap|n/?a", when.strip()):
            fails.append(f"{cid}: by when is '{when}'. Ask the user for a date and time, or mark the open question [CONFIRM: ...]")
        if done.lower() not in ("yes", "no"):
            fails.append(f"{cid}: Done is '{done}'. Write yes or no")
        if PROPOSED.search(rowtext):
            fails.append(f"{cid}: a control the tool proposed. The user chooses the controls: ask the user the control questions in order, and only their answer goes on the sheet")
        elif not TAG.search(basis):
            fails.append(f"{cid}: no basis. Cite the user's fact or the source the control comes from")
        resolve(cid, basis + " " + what)
        trace_numbers(cid, what + " " + who, cite_from=rowtext)
        trace_numbers(f"{cid} by when", CONFIRM.sub("", when), pool=all_nums)
        prob_words(cid, what, cite_from=rowtext)
    for n, r in rows.items():
        c = r["c"]
        for i in r["ids"]:
            if i not in ctrls:
                fails.append(f"hazard {n}: lists {i}, which is not in the Controls table")
        kinds = {ctrls[i]["kind"] for i in r["ids"] if i in ctrls}
        if r["sr"] > r["si"]:
            if not (kinds & {"remove", "substitute", "separate", "gear"}):
                fails.append(f"hazard {n}: severity drops from {c[4]} to {c[8]} with only a procedure. A severity drop needs remove, substitute, separate, or gear")
            elif r["si"] == 0 and not (kinds & {"remove", "substitute", "separate"}):
                fails.append(f"hazard {n}: gear alone lowers the worst severity ({c[4]}). Gear never lowers the worst severity by itself")
        if r["li"] == sorted(rank, key=lambda k: rank[k])[-1] or rank.get(r["li"], 0) >= rank.get("high", 3):
            if kinds and kinds <= {"procedure", "gear"}:
                warns.append(f"hazard {n}: a {r['li'].capitalize()} hazard held only by procedure and gear, the bottom of the hierarchy. Ask first whether it can be removed, substituted, or separated")

    # Levels and sign off
    worst = max((rank.get(lr, 0) for _, lr in residuals), default=0)
    wname = next((lr for _, lr in residuals if rank.get(lr, 0) == worst), "")
    m = re.search(r"^##\s*Highest residual:\s*(.+?)\s*$", text, re.M | re.I)
    if not m:
        fails.append("no '## Highest residual:' line")
    elif residuals and m.group(1).lower() != wname:
        fails.append(f"highest residual line says {m.group(1)}. The rows give {wname.capitalize()}")
    s = re.search(r"^##\s*Sign off:\s*(.*)$", text, re.M | re.I)
    need = sign.get(wname, "")
    if not s or not s.group(1).strip():
        fails.append("no '## Sign off:' line")
    elif need and need.lower() not in s.group(1).lower():
        fails.append(f"sign off line must name '{need}' for a {wname.capitalize()} highest residual. Never lower a rating to change who signs")
    elif not need and wname:
        fails.append(f"the sign off table has no row for {wname.capitalize()}")
    if not own_sign and wname == "high" and s and "in writing" not in s.group(1).lower():
        fails.append("a High residual is signed in writing")
    # High-risk training cells from the override (MCO 5100.29C Volume 2, para 040302). IDs are in references/usmc-rm.md
    hrt_rows = [n for n, r in rows.items() if HIGH_RISK["cells"] and (r["c"][8].lower(), r["c"][9].lower()) in HIGH_RISK["cells"]]
    if hrt_rows:
        cell = rows[hrt_rows[0]]["c"]
        need_h = HIGH_RISK["sign"] or ""
        if need_h and (not s or need_h.lower() not in s.group(1).lower()):
            fails.append(f"hazard {', '.join(map(str, hrt_rows))}: a residual of {cell[8]} {cell[9]} is high-risk training (residual IA, IB, IIA, or IIB). The sign off must name '{need_h}' [RM-51]")
        if re.search(r"(?i)\bbattalion commander\b", text) and need_h:
            warns.append(f"high-risk training: the sheet says 'battalion commander'. Write '{need_h}' in the order's words; that commander may sit at another echelon [RM-51]")
        hp = section(text, "High-risk training")
        if hp is None or len(hp.strip()) < 40:
            fails.append("high-risk training needs a ## High-risk training part with the Emergency Action Plan minimums, the cease training and training time out procedure, a primary and secondary communications plan for stopping training, and a pre-execution final brief checklist [RM-52]")
        else:
            miss = [w for w, pat in (("primary communications", r"primary"), ("alternate communications", r"alternate"),
                                     ("telephone numbers", r"telephone|phone number"), ("radio channels", r"radio channel|channel"),
                                     ("call signs", r"call ?signs?"), ("locations of emergency equipment", r"emergency equipment"),
                                     ("equipment shutdown procedures", r"shut ?down"), ("muster site", r"muster"))
                    if not re.search(pat, hp, re.I)]
            if miss:
                fails.append(f"high-risk training part: the Emergency Action Plan is missing {', '.join(miss)} [RM-53]")
            if not re.search(r"cease training|training time out", hp, re.I):
                fails.append("high-risk training part: no cease training or training time out procedure, and no rule that training does not reconvene until the issue is resolved [RM-54]")
            if not re.search(r"secondary", hp, re.I):
                fails.append("high-risk training part: no primary and secondary communications plan for stopping training [RM-55]")
            if not re.search(r"final brief", hp, re.I):
                fails.append("high-risk training part: no pre-execution final brief checklist [RM-56]")

    qb = section(text, "Qualified person or authority")
    if qb is None or len(qb.strip()) < 10:
        fails.append("no ## Qualified person or authority part. Name what the venue, the local authority, an insurer, or the organization may require, or ask")
    else:
        resolve("Qualified person or authority", qb)
        if not TAG.search(qb) and not CONFIRM.search(qb):
            fails.append("Qualified person or authority: every line is a fact the user gave (cite it) or a question for an office ([CONFIRM: ask ...]). The tool never decides that nothing is required")
    plan_text = "\n".join(filter(None, [facts, hb, section(text, "Controls")]))
    for name, pat in TRIGGERS:
        mm = re.search(pat, plan_text, re.I)
        if mm and not re.search(pat, qb or "", re.I):
            msg = f"the plan mentions '{mm.group(0)}' ({name}). Ask whether the venue, the local authority, an insurer, or the organization requires a permit or a qualified person for it, and record the answer under Qualified person or authority"
            (fails if final else warns).append(msg)

    eb = section(text, "Emergency plan")
    if eb is None or len(eb.strip()) < 40:
        fails.append("no ## Emergency plan with content: who calls emergency services, where responders are met, where first aid is, how people are told")
    else:
        for need_, pat in (("who calls emergency services", r"911|112|999|emergency services|emergency number|ambulance"),
                           ("where responders are met", r"\bmeet|\bmeets|entrance|gate|meeting point"),
                           ("where the first aid kit is and who holds it", r"first aid"),
                           ("how people are told", r"\btell|\btells|\btold|announce|whistle|text|signal|megaphone|horn")):
            if not re.search(pat, eb, re.I):
                fails.append(f"emergency plan: {need_} is missing")
        resolve("Emergency plan", eb)
        trace_numbers("Emergency plan", eb, pool=all_nums | EMERGENCY_NUMBERS)
    if worst >= rank.get("medium", 2):
        st = section(text, "Stop rule")
        if st is None or len(st.strip()) < 30:
            fails.append("a Medium or High residual needs a ## Stop rule: anyone can stop the event, the signal, the conditions that require a stop, and what happens before it restarts")
        else:
            if not re.search(r"\banyone\b", st, re.I):
                fails.append("Stop rule: anyone present can stop the event. Say so")
            if not re.search(r"\bif\b|\bwhen\b", st, re.I):
                warns.append("Stop rule: name the conditions that require a stop (IF ... THEN)")

    check = section(text, "Before the event starts")
    open_ctrls = [cid for cid, v in ctrls.items() if v["done"] == "no"]
    for cid in open_ctrls:
        if not check or not re.search(r"\b" + cid + r"\b", check):
            fails.append(f"{cid} is not done and is not on the ## Before the event starts checklist")
    if open_ctrls and check and not re.search(r"not in place", check, re.I):
        fails.append("Before the event starts: say who confirms each item and by when, and what happens when a control is not in place (the event does not start, or the hazard goes back to its Initial rating and the sign off that rating needs)")

    sg = section(text, "Signed")
    if sg is None or not re.search(r"^Signed by:", sg, re.M):
        fails.append("no ## Signed part with a 'Signed by:' line (role, date signed, open CONFIRM marks at signing)")

    rev = section(text, "Review")
    if rev is None:
        fails.append("no ## Review part")
    elif not re.search(r"near miss|injur|change|did not work", rev, re.I):
        warns.append("the Review part names no trigger for an earlier review (a change, a near miss, an injury, a control that did not work)")
    if "Date" in hv and "Review by" in hv:
        d0, d1 = parse_date(hv["Date"]), parse_date(hv["Review by"], end_of_month=True)
        if not d0:
            fails.append(f"header: Date '{hv['Date']}' is not in the form June 6, 2026")
        if not d1:
            fails.append(f"header: Review by '{hv['Review by']}' is not a month and year")
        if d0 and d1 and (d1 < d0 or months_between(d0, d1) > 12):
            fails.append(f"header: Review by {hv['Review by']} is not after the event and within 12 months of it (OSHA 3885: at least annually)")

    # Names, dashes, open marks
    for mm in COURTESY.finditer(text):
        if mm.group(1) == "Dr" and re.search(r"(?:[A-Z][a-z]+|\d+)\s+$", text[:mm.start()]):
            continue  # a street, such as Oak Dr. Springfield
        fails.append(f"a person's name ('{mm.group(0)}'). Write the role, or <PERSON>")
    for mm in re.finditer(r"\b[A-Z][a-z]+\b", text):
        if mm.group(0) in FIRST_NAMES and not re.search(r"(?:St\.|Saint)\s+$", text[:mm.start()]):
            fails.append(f"a person's name ('{mm.group(0)}'). Write the role, or <PERSON>")
            break
    if chr(0x2014) in text or chr(0x2013) in text:
        fails.append("em or en dash present")
    nconf = len(CONFIRM.findall(text))

    worst_txt = f"highest residual {wname.capitalize()}" if wname else "no residual"
    print(f"RISK CHECK: {path}  {len(rows)} hazards, {worst_txt}{', final' if final else ''}")
    if nconf:
        msg = f"{nconf} CONFIRM mark{'s' if nconf != 1 else ''} open. Close each before anyone signs"
        (fails if final else warns).append(msg)
    for w in warns:
        print(f"  WARN  {w}")
    for f in fails:
        print(f"  FAIL  {f}")
    if not warns and not fails:
        print("  clean")
    print(f"  -> {len(fails)} failures, {len(warns)} warnings")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
