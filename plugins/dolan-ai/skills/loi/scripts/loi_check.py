#!/usr/bin/env python3
"""Check a letter of instruction, warning order, unit order, or bulletin before the user signs or passes it.

Usage:  python3 loi_check.py <draft.docx|.md|.txt> --form loi|warno|order|bulletin [--notes notes.md]

FAIL: a paragraph missing or out of order, a number, date, or time the notes do not have, a date on the wrong weekday,
a name, a phone number, TBD, a live fire event without its safety items, an order or bulletin that breaks MCO 5215.1K.
WARN: a task with no time or no owner, soft words, working labels. It cannot tell a bad plan or a wrong fact.
Text in [brackets] is an open blank or a suggestion: it is listed for the user and not held to the notes.
Exit 0 = nothing to fix, 1 = something to fix, 2 = could not run.
"""
import re
import sys
from datetime import date

K = "MCO 5215.1K encl (1)"
EXEC = ["Commander's Intent and Concept of Operations", "Subordinate Element Missions", "Coordinating Instructions"]
FIVE = ["Situation", "Mission", "Execution", "Administration and Logistics", "Command and Signal"]
FORMS = {  # the paragraphs, the one that may sit second, and where the format comes from
    "loi": (FIVE, "Cancellation", f'{K} ch 2 for the five paragraphs. No order sets a letter of instruction\'s format'),
    "order": (FIVE, "Cancellation", f'{K} ch 1 para 3.b.(6): "Be written in the 5-paragraph format"'),
    "warno": (["Situation", "Mission", "General Instructions", "Specific Instructions"], None, "MCRP 3-10A.4, appendix C, figure C-1"),
    "bulletin": (["Purpose", "Action", "Reserve Applicability"], "Cancellation", f'{K} ch 3 para 11: "The paragraphs below are the major paragraphs that appear in a bulletin."'),
}
FULL = "January February March April May June July August September October November December".split()
MONTHS = "jan feb mar apr may jun jul aug sep oct nov dec".split()
MON = r"(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?"
DAYS = "Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split()
WORDS = {w: str(i) for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve".split())}
GRADE = r"(?:(?:Pvt|P[Ff][Cc]|LCpl|Cpl|Sgt|SSgt|GySgt|MSgt|1stSgt|MGySgt|SgtMaj|2ndLt|1stLt|Lt|Capt|Maj|LtCol|Col)\.?|Private|Gunny|Sergeant|Corporal|Lieutenant|Captain|Major|Colonel)"
NOT_NAMES = {"Major", "General", "Instructor", "Board", "Course", "Select", "Of", "In", "The", "Or", "And", "At", "On", "Is"}
SOFT = r"\b(as required|as needed|as necessary|as appropriate|as soon as possible|asap|in a timely manner|and/or|etc)\b"
TIME = r"<DATE \d+>|\bD(?:-Day|[-+]\d+)\b|\b\d{4}\b|\b\d{1,2} " + MON + r"|\b(?:daily|weekly|monthly|quarter|day|days|hour|hours|before|after|until)\b|\["
LIVE = r"(?i)\b(?:live[- ]fire|range safety|range control|RSO|DODIC|ammunition|ammo)\b"
RM = "MCO 5100.29C Vol 2 para 040304.B"
RANGE = [  # what a live fire event has to cover, and why
    (r"(?i)officer in charge|\bOIC\b", "the officer in charge (OIC)", 'MCO 3550.10 encl (1) ch 5 has range control certify "range Officers-in-Charge (OICs) and Range Safety Officers (RSOs)"'),
    (r"(?i)range safety officer|\bRSO\b", "the range safety officer (RSO)", 'MCO 3550.10 encl (1) ch 5 has range control certify "range Officers-in-Charge (OICs) and Range Safety Officers (RSOs)"'),
    (r"(?i)corpsman|\bmedic\b|\bEMT\b|emergency medical technician", "a corpsman or medic", 'MCO 3550.10 encl (1) p 5-4: "For live fire training, a qualified medical person is ... (e.g., Navy Corpsman or Army Medic), or a civilian possessing a current Emergency Medical Technician, or higher certification"'),
    (r"(?i)risk assessment|\bRAW\b", "the risk assessment worksheet", f'{RM}: "High Risk Training events should use a risk assessment worksheet."'),
    (r"(?i)evacuat|medevac|casevac|emergency action plan", "the evacuation route or emergency action plan", f'{RM}.1 asks for "all immediate emergency procedures"'),
    (r"(?i)cease[- ]?fire", "who may call a cease fire", "a common range item, not from an order in this tool"),
    (r"(?i)range control", "contact with range control", "a common range item, not from an order in this tool"),
    (r"(?i)ammunition|\bammo\b", "ammunition draw and turn in", "a common range item, not from an order in this tool"),
]
BARRED = r"(?i)\b(leave|liberty|assumption of command|alcohol\w*|mail|command security)\b"
FAIL, WARN = [], []


def load(path):
    """The draft's lines. A Word file gives its paragraphs."""
    if path.lower().endswith(".docx"):
        try:
            import docx
        except ImportError:
            sys.exit("python-docx is required: pip install python-docx")
        return [p.text for p in docx.Document(path).paragraphs]
    return open(path, encoding="utf-8").read().splitlines()


def tree(lines):
    """Paragraphs as (level, marker path, title, text). '3.' is level 0, 'a.' 1, '(1)' 2, '(a)' 3."""
    out, path = [], []
    for ln in lines:
        m = re.match(r"\s*(?:[*_]{2})?(\d{1,2}\.|[a-z]\.|\(\d{1,2}\)|\([a-z]\))(?:[*_]{2})?\s+(.*\S)", ln)
        if m:
            mk, t = m.group(1), re.sub(r"\*\*|__", "", m.group(2))
            lv = [r"\d+\.", r"[a-z]\.", r"\(\d+\)", r"\([a-z]\)"].index(next(p for p in (r"\d+\.", r"[a-z]\.", r"\(\d+\)", r"\([a-z]\)") if re.fullmatch(p, mk)))
            path = path[:lv] + [mk.rstrip(".") if lv < 2 else mk]
            title = re.match(r"([^.:]{2,70})(?:[.:]|$)", t)
            out.append([lv, "".join(path), title.group(1).strip() if title else "", t])
        elif out and ln.strip():
            if re.match(r"DISTRIBUTION:|[A-Z][A-Z.\s]{3,}$", ln.strip()):
                break                                  # the signature: the paragraphs are over
            out[-1][3] += " " + ln.strip()
    return out


def under(ps, i):
    """The paragraphs below paragraph i."""
    j = i + 1
    while j < len(ps) and ps[j][0] > ps[i][0]:
        j += 1
    return ps[i + 1:j]


def low(s):
    return s.lower().replace("\u2019", "'")


def facts(text):
    """Every date as (day, month), clock time, and other number in a text."""
    t = text.replace(",", "")
    dates, rest = set(), t
    for m in re.finditer(r"\b(\d{1,2}) " + MON + r"(?: (20\d\d)\b)?|\b" + MON + r" (\d{1,2})(?:st|nd|rd|th)?\b(?: (20\d\d)\b)?", t, re.I):
        d, mo, y = (m.group(1), m.group(2), m.group(3)) if m.group(1) else (m.group(5), m.group(4), m.group(6))
        dates.add((int(d), MONTHS.index(mo[:3].lower()) + 1, int(y) if y else None))
        rest = rest.replace(m.group(0), " ")
    nums = set()
    for m in re.finditer(r"\b(\d{1,2})(?::(\d\d))? ?([ap])\.?m\b", rest, re.I):
        h = int(m.group(1)) % 12 + (12 if m.group(3).lower() == "p" else 0)
        nums.add(f"{h:02d}{m.group(2) or '00'}")
    rest = re.sub(r"\b(\d+)(?=(?:m|km|mi|ft|yd|yds|lb|lbs|k|mm)\b)", r"\1 ", rest)   # 400m is 400
    rest = re.sub(r"\b(\d{1,2}):(\d\d)\b", lambda m: m.group(1).zfill(2) + m.group(2), rest)
    nums |= set(re.findall(r"(?<![\w.-])\d+(?:\.\d+)?(?![\w]|\.\d)", rest))
    nums |= {WORDS[w] for w in re.findall(r"[a-z]+", rest.lower()) if w in WORDS}
    return dates, nums


def main():
    a = sys.argv[1:]
    opt = {f: a[a.index(f) + 1] for f in ("--form", "--notes") if f in a and a.index(f) + 1 < len(a)}
    if not a or a[0].startswith("--") or opt.get("--form") not in FORMS:
        print(__doc__)
        return 2
    try:
        lines = load(a[0])
        notes = open(opt["--notes"], encoding="utf-8").read() if "--notes" in opt else None
    except OSError as e:
        print(f"cannot read: {e}")
        return 2
    form = opt["--form"]
    want, second, why = FORMS[form]
    ps = tree(lines)
    top = [p for p in ps if p[0] == 0]
    if not top:
        print("FAIL no numbered paragraphs found (1. Situation. ...)")
        return 1
    whole = "\n".join(lines)
    body = " ".join(p[3] for p in ps)
    shown = re.sub(r"\[[^\]]*\]", "[ ]", body)         # what the draft states as fact

    # Paragraphs, in order
    have = [low(p[2]) for p in top]
    at = [next((i for i, h in enumerate(have) if h.startswith(low(w)) or (w == "Specific Instructions" and "specific instructions" in h)), None) for w in want]
    for w, i in zip(want, at):
        if i is None:
            FAIL.append(f"no {w} paragraph. {why}")
    found = [i for i in at if i is not None]
    if found != sorted(found):
        FAIL.append(f"the paragraphs are out of order: {', '.join(p[2] for p in top)}. It should run {', '.join(want)}")
    if second and "cancellation" in have and have.index("cancellation") != 1:
        FAIL.append(f'Cancellation is paragraph {have.index("cancellation") + 1}. {K} ch 2 para 3.b: "This is always the second paragraph, if needed."')
    if form in ("loi", "order") and at[2] is not None:
        titles = [low(p[2]) for p in under(ps, ps.index(top[at[2]]))]
        for w in EXEC + ["Commander's Intent", "Concept of Operations"]:
            if low(w) not in titles:
                FAIL.append(f"Execution has no {w} paragraph. {K} ch 2 para 3.d and figure 2-2")
    if form == "warno":
        if not re.search(r"(?i)time schedule|timeline|schedule", " ".join(p[2] for p in ps)):
            FAIL.append('no time schedule. MCRP 3-10A.4 p 2-2: "At minimum, it should include ... a timeline to prepare for combat."')
        if not re.search(r"(?i)\b(full|complete|operation|follow[- ]on) order\b|\border (?:comes|follows|will be issued)|letter of instruction", body):
            WARN.append('it does not say when the full order comes. MCRP 3-10A.3 p 3-13 lists "Time and location for issuing the operation order."')
    for i, p in enumerate(ps):
        kids = [q for q in under(ps, i) if q[0] == p[0] + 1]
        if len(kids) == 1:
            FAIL.append(f'{p[1]} has one subparagraph. {K} ch 1 para 32.h: "When a paragraph is subdivided, it must have at least two subdivisions"')

    # Facts
    dates, nums = facts(shown)
    if notes is not None:
        nd, nn = facts(notes)
        nd2 = {(d, m) for d, m, _ in nd}
        years = {str(y) for _, _, y in nd if y}
        for d, m, y in sorted(dates, key=lambda x: (x[1], x[0])):
            if (d, m) not in nd2:
                FAIL.append(f"{d} {FULL[m - 1]} is not in the notes. Take it out, or write it as [confirm: {d} {FULL[m - 1]}]")
            elif y and years and str(y) not in years:
                FAIL.append(f"{d} {FULL[m - 1]} {y}: the notes do not have the year {y}")
        loose = re.sub(r"(?i)\b(?:MCO|MCRP|MCTP|NAVMC|SECNAV|MARADMIN|MCBul|\w+Bul|\w+O)\s[\w.\-/]+(?:,? (?:Volume|Vol|ch|chapter|para|paragraph|encl) [\w.()]+)*|<[A-Z]+ \d+>|\bD[-+]\d+|\b(?:1st|2nd|3rd|\d+th)\b", " ", shown)
        given = set(re.findall(r"\bD[-+]\d+", notes))
        for n in sorted(facts(loose)[1] - nn - years - {"1"}):
            FAIL.append(f"{n} is not in the notes. Take it out, or write it as [confirm: {n}]")
        for n in sorted(set(re.findall(r"\bD[-+]\d+", shown)) - given):
            FAIL.append(f"{n} is not in the notes. Take it out, or write it as [confirm: {n}]")
    for m in re.finditer(r"\b(" + "|".join(DAYS) + r"),? (\d{1,2}) " + MON + r" (\d{4})", body):
        try:
            real = DAYS[date(int(m.group(4)), MONTHS.index(m.group(3)[:3].lower()) + 1, int(m.group(2))).weekday()]
        except ValueError:
            FAIL.append(f"{m.group(0)} is not a real date")
            continue
        if real != m.group(1):
            FAIL.append(f"{m.group(0)} is a {real}. Ask which one is right")
    if re.search(r"\b(TBD|TBA|XXX+)\b", body):
        FAIL.append("TBD left in the draft. Say what is missing and who would know: [fill in: ...]")
    for m in re.finditer(r"\b" + GRADE + r" ([A-Z][a-z]{2,})\b", body):
        if m.group(1) not in NOT_NAMES and not re.fullmatch(GRADE, m.group(1)):
            FAIL.append(f'"{m.group(0)}" names a Marine. Use the billet')
    if re.search(r"\(?\b\d{3}\)?[-. ]\d{3}[-. ]\d{4}\b|\b\d{3}-\d{4}\b", body):
        FAIL.append("a phone number is in the draft. Use <PHONE 1> and put it in on your own computer")

    # Tasks
    for i, p in enumerate(ps):
        if low(p[2]) == "subordinate element missions":
            for q in (q for q in under(ps, i) if q[0] == p[0] + 1):
                j = ps.index(q)
                if not re.search(TIME, " ".join([q[3]] + [x[3] for x in under(ps, j)]), re.I):
                    WARN.append(f"{q[1]} {q[2]}: the task does not say when")
        for m in re.finditer(r"([^.]*\b(?:will|shall|must) be (?:provided|available|conducted|coordinated|completed|drawn|issued|set up|cleaned|arranged)\b(?! by)[^.]*)", p[3]):
            WARN.append(f'{p[1]} does not say who: "{m.group(1).strip()}"')
        for m in re.finditer(SOFT, p[3], re.I):
            WARN.append(f'{p[1]} says "{m.group(0)}". Say when, how many, or who decides')

    # Live fire
    if re.search(LIVE, shown):
        for pat, what, src in RANGE:
            if not re.search(pat, body):
                FAIL.append(f"live fire, and it does not cover {what}. Source: {src}. The base's range control checklist wins")

        if not re.search(r"<(?:DATE|PLACE|UNIT) \d+>", whole):
            WARN.append("live fire with no labels. On a personal account the unit, place, and date go in as <UNIT 1>, <PLACE 1>, <DATE 1>")

    # Orders and bulletins
    canc = re.search(r"(?m)^\s*Canc( frp)?:\s*" + MON + r" (\d{4})", whole)
    if form == "order":
        if canc:
            FAIL.append(f'an order has no cancellation date. {K} ch 1 para 3.b: "meant to be a permanent reference". For a one time rule, write a bulletin')
        desig = re.search(r"(?m)^\s*(COMPANY|BATTERY|DETACHMENT|PLATOON)\b.*\bORDER\b", whole)
        subj = re.search(r"(?m)^Subj:\s*(.+)", whole)
        if desig and subj and re.search(BARRED, subj.group(1)):
            FAIL.append(f'{subj.group(1).strip()}: {K} ch 1 para 5.c: "Do not issue supplements below the battalion or squadron level on the following subjects", and this is one. A separately detached command may')
        if "effective the date signed" not in body:
            WARN.append(f'Signal does not read "This Order is effective the date signed." ({K} ch 2 para 5.b)')
    if form == "bulletin":
        if not canc:
            FAIL.append(f'no Canc: line above the number. {K} ch 1 para 3.c: a bulletin "must have a self-canceling provision"')
        else:
            signed = re.search(r"(?m)^\s*\d{1,2} " + MON + r" (\d{2,4})\s*$", whole)
            if signed:
                y = int(signed.group(2)) + (2000 if len(signed.group(2)) == 2 else 0)
                gap = (int(canc.group(3)) - y) * 12 + MONTHS.index(canc.group(2)[:3].lower()) - MONTHS.index(signed.group(1)[:3].lower())
                if gap > 12 or gap < 0:
                    FAIL.append(f'it cancels {gap} months after it is signed. {K} ch 1 para 3.c: "up to 12 months, but no longer"')
            if canc.group(1) and "cancellation contingency" not in have:
                FAIL.append(f'Canc frp needs a Cancellation Contingency paragraph, last. {K} ch 3 para 2.b: "the last paragraph of the bulletin must contain a brief description of the contingency"')

    for m in FAIL:
        print("FAIL " + m)
    for m in WARN:
        print("WARN " + m)
    for b in dict.fromkeys(re.findall(r"\[[^\]]+\]", whole)):
        print("OPEN " + b)
    if len(set(re.findall(r"\[[^\]]+\]", " ".join(p[3] for p in ps)))) > 12:
        print("WARN over 12 open brackets in the paragraphs. Keep the ones that stop the event or the signature, and name the rest in one line of the reply")
    labels = sorted(set(re.findall(r"<[A-Z]+ \d+>", whole)))
    if labels:
        print("LABELS to put back on a government computer: " + ", ".join(labels))
    print(f"-> {len(ps)} paragraphs checked: {len(FAIL)} to fix, {len(WARN)} to read" + ("" if notes is not None else ". No notes given, so no fact was checked"))
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
