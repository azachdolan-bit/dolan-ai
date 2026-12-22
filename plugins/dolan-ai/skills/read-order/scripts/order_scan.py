#!/usr/bin/env python3
"""Read an order, a MARADMIN, or a tasker, and list everything in it that could be missed. Read only.

Usage:  python3 order_scan.py scan <order.txt or .pdf> [--today 2026-12-08]
        python3 order_scan.py text <order.txt or .pdf>
        python3 order_scan.py stack <order> <order> ...
        python3 order_scan.py find "<word>|<phrase>" <order> ...
        python3 order_scan.py count <start date> <days> [--working]

  scan   who it applies to, whether it is still in effect, every due date, every other date, every duty with who owes
         it, and what to check: a weekday that does not fit its date, a paragraph, reference, or enclosure that is
         named and not there, and one task given two dates
  text   the same order with its paragraphs named in full (4.b.(1)(a)), to read end to end
  stack  several orders, newest first: which one names which, every line that changes, suspends, restores, or cancels
         something, and the paragraph it touches in the older order
  find   every paragraph that holds a word, with its order, so a long one can be searched. Upper and lower case are the same
  count  the date that many days after (or, with a minus, before) a start date. --working skips weekends and federal
         holidays. The start date itself is not counted

The scan is a net, not the reading. It catches dates and duty words. A person reads the order for what it means.

Exit 0 = scanned. Exit 2 = nothing readable. Exit 3 = marked CUI, FOUO, or classified, or not for public release: stop.
"""
import argparse
import datetime as dt
import os
import re
import subprocess
import sys

sys.dont_write_bytecode = True
MON = "jan feb mar apr may jun jul aug sep oct nov dec".split()
FULL = "January February March April May June July August September October November December".split()
M = r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|June?|July?|Aug(?:ust)?|Sept?(?:ember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)(?![a-z])"
WD = r"(?:Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)day"
DATE = re.compile(rf"(?:(?P<wd>{WD}),? (?:the )?)?(?:"
                  rf"(?P<d4>\d{{2}})\d{{4}}[A-Z] ?(?P<m4>{M}) ?(?P<y4>\d{{4}}|\d{{2}})"
                  rf"|(?P<d1>\d{{1,2}}) ?(?P<m1>{M})\.?(?:,? ?(?P<y1>20\d\d|(?<!, )(?<!,)\d\d(?!\d|:|[A-Z])))?"
                  rf"|(?P<m2>{M})\.? (?P<d2>\d{{1,2}})(?!\d)(?:st|nd|rd|th)?(?:,? (?P<y2>20\d\d))?"
                  r"|(?P<m3>\d{1,2})/(?P<d3>\d{1,2})/(?P<y3>20\d\d|\d\d)"
                  r"|(?P<y5>20\d\d)-(?P<m5>\d\d)-(?P<d5>\d\d))(?![\d/])", re.I)
N = r"(?:[a-z]+(?:-[a-z]+)? ?\(\d+\)|\(?\d+\)?|one|two|three|four|five|six|seven|ten|fourteen|thirty|sixty|ninety)"
PERIOD = re.compile(rf"\b(?:within|no later than|not later than|nlt|at least|not more than|no more than)?\s*(?:the (?:first|next) )?{N}[ -](?:working |calendar |business |duty )?(?:days?|hours?|weeks?|months?|minutes?)\b"
                    r"(?:[^.;]{0,25}?\b(?:of|from|after|before|prior to|following|upon)\b[^.;,]{0,60})?", re.I)
BY = re.compile(r"\b(?:NLT|no later than|not later than|by|due|suspense|deadline|before|prior to|until|submi\w+|expires?|arrive|COB|close of business)\b", re.I)
HARD = re.compile(r"\b(?:NLT|no later than|not later than|due|suspense|deadline|COB|close of business|within)\b", re.I)
OFTEN = re.compile(r"\b(?:daily|weekly|bi-?weekly|monthly|quarterly|semi-?annual(?:ly)?|annual(?:ly)?|each (?:day|week|month|quarter|year)|every (?:(?:\d+|two|three|four|five|six|twelve) )?(?:day|week|month|quarter|year)s?)\b", re.I)
NOW = re.compile(r"\b(?:immediately|as soon as (?:possible|practicable)|upon receipt|without delay)\b", re.I)
DDAY = re.compile(r"\b[DTL] ?[-+] ?\d{1,3}\b(?!-)")
MONTH = re.compile(rf"(?i)\b(?:NLT|no later than|not later than|by|due|due in|before) (?:the end of |end of )?({M},? 20\d\d)\b")
EVENT = re.compile(r"\b(?:(?:NLT|no later than|not later than) (?!\d|\(|" + M + r"\b)|(?:prior to|before) (?!\d|" + M + r"\b))(?:(?:the|their|his|her|your|each|any|a|an) )?[\w-]+(?: [\w-]+){0,4}", re.I)
DUTY = re.compile(r"\b(shall|will|must|(?:is|are) (?:required|directed|to be|responsible)|(?:is|are) to (?=[a-z]+\b))\b", re.I)
SOFT = re.compile(r"\b(should|(?:is|are) (?:encouraged|recommended|highly encouraged))\b", re.I)
VERBS = ("submit report notify ensure forward complete conduct provide appoint attend confirm maintain coordinate review send return sign update "
         "include identify designate verify schedule register contact bring turn post record comply inspect prepare publish establish validate use do "
         "nominate endorse brief track print").split()
MARK = re.compile(r"^\W*(?:(?:TOP )?SECRET\b(?:$|//.*)|CONFIDENTIAL\b(?:$|//.*)|CUI\b(?:$|//.*)|CONTROLLED(?: UNCLASSIFIED INFORMATION)?\b(?:$|//.*)|(?:UNCLASSIFIED//)?FOR OFFICIAL USE ONLY\W*$|(?:UNCLASSIFIED//)?FOUO\W*$|UNCLASSIFIED//(?:FOUO|FOR OFFICIAL).*|DISTRIBUTION STATEMENT [B-F]\b.*)\W*$", re.M)
PORTION = re.compile(r"^\s*(?!(?:REFS?|References?|Encls?|Enclosures?|Paras?|Paragraphs?)\b)(?:[\w.()]+\s+)?\((?:CUI|C|S|TS|S//[A-Z]+|FOUO)\)\s", re.M)
# A federal holiday that falls on a weekend is kept on the nearest weekday
FIXED = ((1, 1), (6, 19), (7, 4), (11, 11), (12, 25))
FLOAT = ((1, 0, 3), (2, 0, 3), (5, 0, -1), (9, 0, 1), (10, 0, 2), (11, 3, 4))


def holidays(y):
    out = set()
    for yy in (y, y + 1):
        for m, d in FIXED:
            x = dt.date(yy, m, d)
            out.add(x - dt.timedelta(1) if x.weekday() == 5 else x + dt.timedelta(1) if x.weekday() == 6 else x)
    for m, wd, n in FLOAT:
        days = [dt.date(y, m, 1) + dt.timedelta(i) for i in range(31)]
        days = [x for x in days if x.month == m and x.weekday() == wd]
        out.add(days[n if n < 0 else n - 1])
    return out


def count(start, n, working=False):
    if not working:
        return start + dt.timedelta(n)
    step, left, day = (1 if n > 0 else -1), abs(n), start
    while left:
        day += dt.timedelta(step)
        if day.weekday() < 5 and day not in holidays(day.year):
            left -= 1
    return day


def show(d, weekday=False):
    return (d.strftime("%A, ") if weekday else "") + f"{d.day} {FULL[d.month - 1]} {d.year}"


def dates(s):
    """Every date in a line: (as written, date or None, weekday as written, day, month)."""
    out = []
    for m in DATE.finditer(s):
        g = m.groupdict()
        k = next(i for i in "12345" if g.get("d" + i))
        mon = int(g["m" + k]) if g["m" + k].isdigit() else MON.index(g["m" + k][:3].lower()) + 1
        y = g["y" + k]
        y = int(y) + (2000 if int(y) < 100 else 0) if y else None
        if not 1 <= mon <= 12:
            continue
        try:
            out.append((m.group(0).strip(), dt.date(y, mon, int(g["d" + k])) if y else None, g["wd"], int(g["d" + k]), mon))
        except ValueError:
            out.append((m.group(0).strip(), "bad", g["wd"], int(g["d" + k]), mon))
    return out


def flat(s):
    for a, b in (("\u201c", '"'), ("\u201d", '"'), ("\u2018", "'"), ("\u2019", "'"), ("\u2013", "-"), ("\u2014", "-"), ("\u00a0", " "), ("\u2011", "-")):
        s = s.replace(a, b)
    return s


def load(path):
    if path.lower().endswith(".pdf"):
        return flat(subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout)
    return flat(open(path, encoding="utf-8", errors="replace").read())


def marked(text):
    return bool(MARK.search(text) or PORTION.search(text))


def body(text):
    """Drop web page menus around a message, page headers and footers, and blank lines."""
    i = text.find("MSGID/")
    if i >= 0 and not re.search(r"^\s*(?:From:|MARINE CORPS (?:ORDER|BULLETIN))", text[:i], re.M):  # a sample message inside an order is not one
        s = [m.start() for m in re.finditer(r"^\s*(?:[RPOZ] )?\d{6}Z [A-Z]{3} \d\d|^\s*(?:MARADMIN|ALMAR)\s+\d+/\d\d\s*$", text[:i], re.M)]
        dtg = [x for x in s if re.match(r"\s*(?:[RPOZ] )?\d{6}Z", text[x:])]
        text = text[(dtg or s or [i])[-1]:]
        e = re.search(r"Release authorized by.*?//", text, re.S | re.I)
        text = text[:e.end()] if e else text
        text = re.sub(r"(GENTEXT/\s*REMARKS\s*/\s*)", r"\1\n", text, flags=re.I)
    out, seen = [], set()
    for l in text.replace("\f", "\n").splitlines():
        t = l.strip()
        if re.fullmatch(rf"(?:MCO|MCBul|NAVMC|[A-Z][A-Za-z]*O) P?\d{{4,5}}R?(?:\.\d+[A-Z]?)?(?: .{{0,20}})?|\d{{1,2}} {M} \d{{4}}", t, re.I):  # a page header
            if t in seen:
                continue
            seen.add(t)
        if not t or re.fullmatch(r"\d{1,3}|\d+-\d+(?:\s+Enclosure \(\d+\))?|Enclosure \(\d+\)", t):
            continue
        out.append(l.rstrip())
    return out


TOKEN = re.compile(r"^(\s*)(?:(\d+(?:\.[A-Za-z0-9]+)+)\.?|(\d{1,2})\.|([a-z])\.|\((\d{1,2})\)|\(([a-z])\))(?=\s+\S|\s*$)\s*(.*)$")


CARRY = re.compile(r"(?i)(?:\b(?:references?|refs?|paras?\.?|paragraphs?|enclosures?|encl|sections?|chapters?|and|or|of|the|in|to|per|from|through|one|two|three)|,)$")


def paragraphs(lines):
    """[(name, text)]. MARADMIN names (3.b.1) are taken as written. Naval order names are built from the outline."""
    out, path, name, prefix = [], [], "header", ""
    message = any("MSGID/" in l for l in lines[:12]) or not re.search(r"(?m)^\s*Subj:", "\n".join(lines)) and bool(re.search(r"(?m)^\d+\.[a-z]\.\d*", "\n".join(lines)))
    out.append(["header", ""])
    for l in lines:
        ch = re.match(r"^\s*(?:Chapter|CHAPTER|Enclosure|ENCLOSURE|Appendix|APPENDIX|Annex|ANNEX) (?:\(?(\d+|[A-Z])\)?)\s*$", l)
        if ch:
            prefix, path = f"{l.strip().lower()}, ", []
            out.append([l.strip(), ""])
            continue
        m = TOKEN.match(l)
        if m and (CARRY.search(out[-1][1]) and out[-1][0] != "header" or message and not m.group(2) and not (m.group(3) and l[:1].isdigit())):
            m = None  # a line that wraps onto "(c) and (d)" or "3.a and" is not a new paragraph
        if m:
            ind, dotted, n, a, pn, pa, rest = m.groups()
            top = n and not (len(path) >= 4 and (n == "1" or len(path) >= 5 and path[4] == str(int(n) - 1) + "."))
            if dotted:
                path, name = [], dotted.lower()
            elif n and top and out[-1][0] == "header" and re.search(r"(?i)\b(?:Ref|Encl):", out[-1][1]) and n != "1":
                m = None
            elif n:
                path = [n] if top else path[:4] + [n + "."]
            elif a:
                path = path[:5] + [a + "."] if len(path) >= 5 else path[:1] + [a]
            elif pn and out[-1][0] == "header":
                m = None
            elif pn:
                path = path[:2] + [pn] if len(path) >= 2 else path[:1] + ["", pn]
            elif pa and out[-1][0] == "header":
                m = None
            elif pa:
                path = (path + ["", "", ""])[:3] + [pa]
            if m:
                if not dotted:
                    p = [x for x in path]
                    name = p[0] if p else ""
                    if len(p) > 1 and p[1]:
                        name += "." + p[1]
                    if len(p) > 2 and p[2]:
                        name += f".({p[2]})"
                    if len(p) > 3:
                        name += f"({p[3]})"
                    name += "".join("." + x.rstrip(".") for x in p[4:])
                out.append([prefix + name, rest.strip()])
                continue
        glue = "" if re.search(r"[a-z]-$", out[-1][1]) and re.match(r"\s*[a-z]", l) else " "
        out[-1][1] = (out[-1][1] + glue + l.strip()).strip()
    return [(n, re.sub(r"\s+", " ", x)) for n, x in out if x]


ABBR = re.compile(r"\b(?:e\.g|i\.e|No|U\.S|para|Ref|Encl|St|Mr|Ms|vs|approx|[A-Z])\.$")


def sentences(s):
    out, last = [], 0
    for m in re.finditer(r"[.?!;:]?\s+(?=-[A-Z][a-z])|[.?!;]\s+(?=[A-Z(\"0-9])", s):
        if ABBR.search(s[last:m.start() + 1]):
            continue
        out.append(s[last:m.end()].strip())
        last = m.end()
    return [x for x in (re.sub(r"^-(?=[A-Z])", "", x) for x in out + [s[last:].strip()]) if x]


def header(text, paras):
    h = " ".join(x for n, x in paras if n == "header")
    num = re.search(r"\b(?:MARADMIN|ALMAR)S?\s*:?\s*\d+/\d\d\b|\b(?:MCO|MCBul|MARINE CORPS (?:ORDER|BULLETIN)|[A-Z][A-Za-z]*O|NAVMC|SECNAVINST|(?!EXECUTIVE)[A-Z]+ (?:ORDER|BULLETIN)) P?\d{4,5}R?(?:\.\d+[A-Z]?)?\b", re.split(r"\b(?:Ref|REF)[:/]", h)[0])
    sub = re.search(r"SUBJ/(.*?)//|Subj:\s*(.*?)(?=\s+(?:Ref|Encl|Copy to):|\s+\d+\.\s|$)", h)
    d = re.search(r"\b(\d\d)\d{4}Z ([A-Z]{3}) (\d\d)\b", h)
    when = None
    if d and d.group(2).lower() in MON:
        when = dt.date(2000 + int(d.group(3)), MON.index(d.group(2).lower()) + 1, int(d.group(1)))
    else:
        ds = [x[1] for x in dates(re.split(r"\b(?:Ref|REF)[:/]", h)[0]) if isinstance(x[1], dt.date)]
        when = ds[0] if ds else None
    return (num.group(0) if num else "no order number", when, (sub.group(1) or sub.group(2)).strip() if sub else "no subject found", h)


def items(paras):
    """Each sentence with a due date in it: (paragraph, sentence, [dates], [periods and rates])."""
    due, other = [], []
    for n, x in paras:
        if n == "header":
            continue
        for s in sentences(x):
            ds = dates(s)
            pr = [m.group(0).strip() for m in PERIOD.finditer(s) if re.search(r"(?i)within|later than|more than|nlt|prior|before|after|from|of the date|following|upon", m.group(0) + s[max(0, m.start() - 15):m.start()])]
            rate = [m.group(0) for r in (OFTEN, NOW, DDAY, MONTH) for m in r.finditer(s)]
            cancel = re.search(r"(?i)\b(?:cancel(?:s|ed|led|lation)?|expires?)\b", s) and not HARD.search(s)
            owed = DUTY.search(s) or first_verb(s)
            ev = [m.group(0) for m in EVENT.finditer(s)] if not ds and not pr and owed else []
            rate = rate or ev
            is_due = (ev or ds and (HARD.search(s) or BY.search(s) and owed) or pr and (owed or HARD.search(s)) or rate and owed or NOW.search(s) or DDAY.search(s) or MONTH.search(s))
            if is_due and not cancel:
                due.append((n, s, ds, pr, rate))
            elif ds:
                other.append((n, s, ds))
    return due, other


def first_verb(s):
    s = re.sub(r"^(?:[A-Z][\w/ ]{2,40}\. ?)?", "", s) if not re.match(r"\w+ ", s) else s
    return re.match(r"(?:%s)\b" % "|".join(VERBS), s.strip(), re.I)


def when_text(ds, pr, start, today):
    out = []
    for w, d, wd, day, mon in ds:
        if d == "bad":
            out.append(f"{w} (no such date)")
        elif d is None:
            out.append(f"{day} {FULL[mon - 1]} (no year in the order)")
        else:
            out.append(show(d, True) + (" PASSED" if today and d < today else ""))
    for p in pr:
        m = re.search(r"\((\d+)\)|(\d+)", p)
        if start and m and re.search(r"(?i)\b(?:of|from|after|following)\b.*\b(?:date of (?:this|the)|this (?:message|order|maradmin|bulletin|letter)|release|publication|date signed)\b", p) and re.search(r"(?i)day", p):
            work = bool(re.search(r"(?i)working|business|duty", p))
            d = count(start, int(m.group(1) or m.group(2)), work)
            out.append(f"{show(d, True)} (counted: {p}, from {show(start)}{', weekends and federal holidays skipped' if work else ''})" + (" PASSED" if today and d < today else ""))
        else:
            out.append(f"\"{p}\"")
    return "; ".join(out)


def owner(s, lead):
    m = re.search(r"\b(?:shall|must)\b", s, re.I) or DUTY.search(s)
    who = s[:m.start()].strip(" ,") if m else ""
    who = re.sub(r"^(?:[A-Z][\w' ]{2,40}\. )", "", who)
    return who if who and len(who) < 90 else lead or "no one named"


NOSTART = " (the order gives no first date here)"
NOISE = set("the a an to of and or for in on by nlt no later than shall will must be is are each one all any with from at this that their its not due date".split())


def stems(s):
    s = DATE.sub(" ", s.lower())
    return {re.sub(r"(?:ing|ed|es|s)$", "", w) for w in re.findall(r"[a-z&]{2,}", s)} - NOISE - {m for m in MON}


def oddities(paras, due, other, start, h):
    out = []
    for n, s, ds, *_ in due + other:
        for w, d, wd, *_x in ds:
            if d == "bad":
                out.append(f"{n}  \"{w}\" is not a date on the calendar")
            elif d and wd and d.strftime("%A").lower() != wd.lower():
                out.append(f"{n}  \"{w}\" is a {d.strftime('%A')}")
    for n, s, ds, *_ in due:
        for w, d, *_x in ds:
            if start and isinstance(d, dt.date) and d < start:
                out.append(f"{n}  \"{w}\" is before the order or message date, {show(start)}")
    names = {n.lower() for n, _ in paras}
    refs = set(re.findall(r"\bREF/([A-Z])/", h)) | set(re.findall(r"\(([a-z]{1,2})\)", " ".join(re.findall(r"Ref:(.*?)(?=Encl:|$)", h))))
    encl = set(re.findall(r"\((\d+)\)", " ".join(re.findall(r"Encl:(.*)$", h))))
    refs = {r.lower() for r in refs}
    for n, x in paras:
        if n == "header" or "," in n:
            continue
        for m in re.finditer(r"\b(?:paragraphs?|para) (\d+(?:\.?\(?[a-z0-9]+\)?)*)", x):
            if re.match(r"\s*(?:,? of (?:reference|ref|enclosure|the|[A-Z])|,? (?:reference|ref|enclosure))", x[m.end():]):
                continue
            want = re.sub(r"[^a-z0-9]", "", m.group(1).lower())
            if want not in {re.sub(r"[^a-z0-9]", "", k) for k in names}:
                out.append(f"{n}  names paragraph {m.group(1)}, and this order has none")
        for m in re.finditer(r"(?i)\b(?:references?|refs?) \(?([a-z])\)?(?=[\s,.;)]|$)", x):
            if refs and m.group(1).lower() not in refs and (("(" in m.group(0)) or m.group(1).isupper()):
                out.append(f"{n}  names reference ({m.group(1).lower()}), and the reference list has none")
        for m in re.finditer(r"(?i)\benclosures? \((\d+)\)", x):
            if m.group(1) not in encl:
                out.append(f"{n}  names enclosure ({m.group(1)}), and the enclosure list has none")
    solid = [(n, s, d) for n, s, ds, *_ in due for w, d, *_x in ds if isinstance(d, dt.date)]
    for i, (n, s, d) in enumerate(solid):
        for n2, s2, d2 in solid[i + 1:]:
            a, b = stems(s), stems(s2)
            who, who2 = (stems(owner(x, "")) - {"one", "named"} for x in (s, s2))
            if n != n2 and d != d2 and (who == who2 or not who or not who2) and len(a & b) >= 3 and len(a & b) / min(len(a), len(b)) >= 0.6:
                out.append(f"{n} and {n2}  may give one task two dates: {show(d)} and {show(d2)}")
    return list(dict.fromkeys(out))


def scan(path, today):
    text = load(path)
    if marked(text):
        print("STOP. This carries a marking or a distribution statement that keeps it out of a personal account.\n"
              "Nothing from it is printed. Do not repeat any of it. Go to privacy-check and its Marine card.")
        return 3
    paras = paragraphs(body(text))
    if len(paras) < 2 and len(text.split()) < 8:
        print("NOTHING READABLE. A scan of a page has no text layer: read the page as a picture, type it out, and check it by eye.")
        return 2
    num, start, subj, h = header(text, paras)
    due, other = items(paras)
    print(f"ORDER SCAN: {num}\n  dated {show(start) if start else 'no date found'}\n  subject: {subj}\n  {len(paras) - 1} paragraphs. Today is taken as {show(today)}")
    print("\nAPPLIES TO")
    hit = [(n, s) for n, x in paras for s in sentences(x) if re.search(r"(?i)\b(?:applicable to|applies to|apply to|not applicable)\b", s)]
    for n, s in hit:
        print(f"  {n}  {s}")
    if not hit:
        print("  no applicability statement found")
    print("\nSTILL IN EFFECT")
    hit = [(n, s) for n, x in paras for s in ([x] if re.match(r"(?i)cancellation\b", x) else sentences(x)) if re.search(r"(?i)\bcancel(?:s|ed|led|lation)?\b|\bexpires?\b|\bsupersede[sd]?\b|\b(?:order|bulletin|maradmin|message|directive) is effective\b|\bin effect\b[^.]{0,30}\b(?:from|through|until)\b|\bCanc(?: frp)?:", s)]
    for n, s in hit:
        late = [d for w, d, *_ in dates(s) if isinstance(d, dt.date) and d < today and re.search(r"(?i)cancel|expire|canc", s)]
        print(f"  {n}  {s}" + ("  <- that date has PASSED" if late else ""))
    if not hit:
        print("  nothing on cancellation found")
    print("\nDUE")
    for n, s, ds, pr, rate in due:
        w = when_text(ds, pr, start, today)
        print(f"  {n}  {'; '.join(x for x in (w, ', '.join(dict.fromkeys(rate))) if x)}{NOSTART if not w and any(OFTEN.search(x) for x in rate) else ''}  |  {s}")
    if not due:
        print("  no due date found")
    print("\nOTHER DATES")
    for n, s, ds in other:
        print(f"  {n}  {when_text(ds, [], start, today)}  |  {s}")
    print("\nDUTIES")
    lead, base = "", ""
    soft, heads = [], {n: x for n, x in paras if len(x.split()) < 9 and not re.search(r"[.:;]$", x) and not DUTY.search(x)}
    for n, x in paras:
        if n == "header":
            continue
        if base and not n.startswith(base):
            lead = base = ""
        above = [h for h in heads if n != h and n.startswith(h) and not re.match(r"\w", n[len(h):])]
        head = f"under \"{heads[max(above, key=len)]}\"" if above else ""
        first = re.match(r"([^.:;-][^.:;]{2,70}?) -[A-Z][a-z]", x)
        if first:  # a heading with a dash list under it: "Tenant Unit Commanders (O-5 / O-6) -Conduct ..."
            head = f"under \"{first.group(1)}\""
        for s in sentences(x):
            if re.search(r"(?i)\b(?:shall|will|must)\s*:$", s) or s.endswith(":") and DUTY.search(s):
                lead, base = owner(s, ""), n
                continue
            m = DUTY.search(s)
            if SOFT.search(s) and not m:
                soft.append((n, s))
            elif m and not (m.group(1).lower() == "will" and re.search(r"(?i)\b(?:board|ceremony|course|class|event|results?|period|message|maradmin|order|bulletin|marines selected|selectees|announcement|nominations|packages|requests|applications)\b[^,;]{0,40}$", s[:m.start()]) and not HARD.search(s)):
                print(f"  {n}  {owner(s, lead or head)}  |  {s}")
            elif lead or first_verb(s):
                print(f"  {n}  {lead or head or 'no one named'}  |  {s}")
    for n, s in soft:
        print(f"  {n}  RECOMMENDED, not required  |  {s}")
    clock = [(n, t, s) for n, x in paras if n != "header" for s in sentences(x)
             for t in re.findall(r"(?i)\b(?:at|from|to|until|till|by|between|and|NLT|than|through)\s+((?:[01]\d|2[0-3])[0-5]\d)\b(?![-/]|\.\d)", s) if not re.match(r"19\d\d|20[2-3]\d", t) and re.search(r"(?i)\b(?:at|from|until|till|NLT|than|begins?|ends?|starts?)\b", s)]
    if len({t for _, t, _ in clock}) > 1:
        print("\nCLOCK TIMES (set them beside each other)")
        for n, t, s in clock:
            print(f"  {n}  {t}  |  {s[:110]}")
    print("\nCHECK THESE")
    odd = oddities(paras, due, other, start, h)
    odd += [f"{n}  \"{w}\" has no year in the order. Say which year you took" for n, s, ds, *_ in due for w, d, *_x in ds if d is None]
    for o in odd:
        print(f"  {o}")
    if not odd:
        print("  nothing found by script. Conflicts in meaning take a reader")
    return 0


ID = r"(?:(?:MARADMIN|ALMAR)S?\s+\d+[-/]\d\d|(?:MCO|MCBul|NAVMC|SECNAVINST|MCTP|MCWP|MCRP|BnO|RegtO)S?\s+P?\d[\d.]*[A-Z]?(?:-\d\d)?(?![\d.]*\d))"
CHANGES = re.compile(r"(?i)\b(?:replaced? (?:with|by)|replaces|superseded?s?|supersedes|rescind(?:s|ed)?|suspend(?:s|ed|ing)?|suspension|cancel(?:s|ed|led)?|will read as follows|is changed|are changed|(?:changes?|updates?) to reference|no longer|in lieu of|except for the changes|remains? (?:unchanged|in effect)|will not be restarted|incorporated into|in addition to the|(?:is|are) now eligible|effective immediately)\b")


def name(s):
    m = re.search(ID, s, re.I)
    return re.sub(r"\s+", " ", m.group(0)).replace("-", "/").upper().replace("MCBUL", "MCBul").replace("BNO", "BnO") if m else ""


def read_doc(path):
    """One order as a dict: num, date, subject, paragraphs, and the orders its reference letters stand for."""
    text = load(path)
    paras = paragraphs(body(text))
    num, start, subj, h = header(text, paras)
    refs = {}
    for a, x in re.findall(r"\bREF/([A-Z])/(.*?)//", h) + re.findall(r"\bREF \(?([A-Z])\)? IS (.*?)(?=\bREF \(?[A-Z]\)? IS |//|$)", h) + re.findall(r"\(([a-z])\) (.*?)(?=\([a-z]\) |Encl:|$)", " ".join(re.findall(r"Ref:(.*?)(?=Encl:|$)", h))):
        if name(x):
            refs[a.lower()] = name(x)
    if not name(num):  # a change cover sheet has no number of its own. The page headers or the file name do
        top = re.findall(rf"(?m)^\s*({ID})(?: CH-?\d+)?\s*$", text)
        num = max(set(top), key=top.count) if top else name(os.path.basename(path).replace("_", " ")) or num
    own = list(re.finditer(rf"MARINE CORPS (?:ORDER|BULLETIN) {re.escape((name(num) or num).split(' ')[-1])}[^\n]*\n.*?\bSubj:\s*(.*?)\n\s*(?:\n|1\.)", text, re.S))
    if own and "Subj:" in text[:own[-1].start()]:  # change pages come first, and the order's own title is on its own letterhead
        subj = re.sub(r"\s+", " ", own[-1].group(1)).strip()
    return {"num": name(num) or num, "date": start, "subj": subj, "paras": paras, "refs": refs, "marked": marked(text), "text": text, "h": h}


def touched(doc):
    """Lines that change another order: (paragraph here, order touched, paragraph touched or "", the line)."""
    out, above = [], {}
    for n, x in doc["paras"]:
        if n == "header":
            continue
        above[n] = x
        up = above.get(n.rsplit(".", 1)[0], "") if "." in n else ""
        up = up if up.rstrip().endswith(":") else ""
        for s in sentences(x):
            if not CHANGES.search(s) and not CHANGES.search(up) and not re.search(r"(?i)\bwill not approve\b", up):
                continue
            hits = []
            for scope in (s, up):
                letters = [l for g in re.findall(r"(?i)\breferences? ((?:\([a-z]\)(?:,? and |, )?)+)", scope) for l in re.findall(r"\(([a-z])\)", g)]
                hits = [doc["refs"][l.lower()] for l in letters if l.lower() in doc["refs"]] + [name(i) for i in re.findall(ID, scope) if name(i) != doc["num"]]
                if hits:
                    break
            hits = list(dict.fromkeys(hits))
            ps = [p.rstrip(".") for p in re.findall(r"(?i)\bparagraphs? (\d+(?:\.?\(?[a-z0-9]+\)?)*)", s)]
            ps = [p for p in ps if not re.search(rf"(?i)paragraphs? {re.escape(p)}\.? (?:of|in) this\b", s)]
            for h in hits or [""]:
                for p in (ps if h and len(hits) == 1 else []) or [""]:
                    out.append((n, h, p, s))
    return out


def stack(paths):
    docs = [read_doc(p) for p in paths]
    for d, p in zip(docs, paths):
        if d["marked"]:
            return scan(p, dt.date.today())
    docs.sort(key=lambda d: d["date"] or dt.date.min, reverse=True)
    here = [d["num"] for d in docs]
    print("STACK, newest first. A newer order controls only what it names. The rest of the older one stands")
    for d in docs:
        inside = [x for x in here if x != d["num"] and (x in d["refs"].values() or x in {name(i) for i in re.findall(ID, d["text"])})]
        print(f"\n  {d['num']}  {show(d['date']) if d['date'] else 'no date found'}  names {', '.join(inside) if inside else 'none of the others'}\n    {d['subj']}")
        away = sorted({v for v in d["refs"].values() if v not in here})
        if away:
            print(f"    also names, not in hand: {', '.join(away)}")
    pairs = [(d, t) for d in docs for t in touched(d)]
    print("\nPARAGRAPHS TOUCHED BY A NEWER ORDER")
    hit = [(d, t) for d, t in pairs if t[1] in here and t[2]]
    for d, (n, h, p, s) in hit:
        print(f"  {h} {p}  <-  {d['num']} {n}  |  {s}")
    if not hit:
        print("  none named by paragraph. Read the lines below")
    print("\nEVERY LINE THAT CHANGES, SUSPENDS, RESTORES, CANCELS, OR KEEPS SOMETHING")
    seen = set()
    for d, (n, h, p, s) in pairs:
        if (d["num"], n, s) not in seen and not (d["num"].startswith("MCO") and not h):
            seen.add((d["num"], n, s))
            print(f"  {d['num']}  {n}  |  {s[:300]}")
    print("\nThe script matches words. A newer order can also change a rule without saying so: read both on the point in question")
    return 0


def page(text, s, para=""):
    """The page number printed at the foot of the page that a sentence or a line starts on, or nothing."""
    ms = list(re.finditer(r"\s+".join(map(re.escape, s.split()[:7])), text))
    if not ms:
        return ""
    ch = re.match(r"chapter (\d+)", para)
    pages = [_foot(text, m) for m in ms]
    return next((p for p in pages if ch and p.startswith(ch.group(1) + "-")), pages[0])


def _foot(text, m):
    end = text.find("\f", m.start())
    foot = [l for l in text[m.start():end if end > 0 else len(text)].splitlines() if l.strip()][-2:]
    n = [x.group(1) for l in foot for x in [re.match(r"\s*(\d+-\d+|\d{1,3})(?:\s+Enclosure \(\d+\))?\s*$", l)] if x]
    return n[-1] if n else ""


def find(what, paths):
    n_hit = 0
    for p in paths:
        d = read_doc(p)
        if d["marked"]:
            return scan(p, dt.date.today())
        for n, x in d["paras"]:
            if n != "header" and re.search(what, x, re.I) and not re.search(r"\.{6}", x):
                n_hit += 1
                hit = [s for s in sentences(x) if re.search(what, s, re.I)]
                if any(len(s) > 600 for s in hit):  # a table or a flowchart read as one long line. Show its rows instead
                    rows = [l for l in d["text"].splitlines() if re.search(what, l, re.I) and " ".join(l.split()) in x]
                    hit = [s for s in hit if len(s) <= 600] + list(dict.fromkeys(" ".join(l.split()) for l in rows))
                for s in hit:
                    at = page(d["text"], s, n)
                    print(f"{d['num']}  {n}{', page ' + at if at else ''}  |  {s[:600]}")
    if not n_hit:
        print("NOTHING FOUND. Try the word the order would use")
        return 1
    return 0


def main():
    ap = argparse.ArgumentParser(description="List what an order asks for, and when.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for c in ("scan", "text"):
        p = sub.add_parser(c)
        p.add_argument("order")
        p.add_argument("--today", type=dt.date.fromisoformat, default=dt.date.today())
    p = sub.add_parser("count")
    p.add_argument("start", type=dt.date.fromisoformat)
    p.add_argument("days", type=int)
    p.add_argument("--working", action="store_true")
    p.add_argument("--inclusive", action="store_true")
    p = sub.add_parser("stack")
    p.add_argument("orders", nargs="+")
    p = sub.add_parser("find")
    p.add_argument("what")
    p.add_argument("orders", nargs="+")
    a = ap.parse_args()
    if a.cmd in ("stack", "find"):
        gone = [p for p in a.orders if not os.path.exists(p)]
        if gone:
            print(f"NOT FOUND: {', '.join(gone)}")
            return 2
        return stack(a.orders) if a.cmd == "stack" else find(a.what, a.orders)
    if a.cmd == "count" and a.inclusive:
        d = count(a.start, a.days - 1, a.working)
        print(f"{show(d, True)}: the last day of {a.days} {'working ' if a.working else ''}days that begin on {show(a.start, True)}, both days counted")
        return 0
    if a.cmd == "count":
        d = count(a.start, a.days, a.working)
        print(f"{show(d, True)}: {abs(a.days)} {'working ' if a.working else ''}days {'after' if a.days >= 0 else 'before'} {show(a.start, True)}"
              + (", weekends and federal holidays skipped. A 96 or a local holiday is not" if a.working else ""))
        return 0
    if not os.path.exists(a.order):
        print(f"NOT FOUND: {a.order}")
        return 2
    if a.cmd == "text":
        t = load(a.order)
        if marked(t):
            return scan(a.order, a.today)
        for n, x in paragraphs(body(t)):
            print(f"[{n}] {x}")
        return 0
    return scan(a.order, a.today)


if __name__ == "__main__":
    sys.exit(main())
