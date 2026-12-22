#!/usr/bin/env python3
"""Check a reading of an order against the order before the user acts on it. Each flag names its rule.

Usage:  python3 read_check.py <reply.md> <order.txt or .pdf> [--today 2026-12-08] [--notes notes.md]
                             [--not-mine "3.b.2,3.b.3"]
        python3 read_check.py <reply.md> <order> [<order> ...] --situation [--today ...] [--notes notes.md]

  --notes     what the user said. A date they gave is theirs, not made up
  --not-mine  paragraphs with a due date that was read and is someone else's, or is no deadline
  --situation the reply answers a situation, or draws on several orders. Every due date is not demanded. Each quote has
              to be in the order named beside it, and a paragraph that a newer order changed is not given as the rule

FAIL  a quote that is not the order's words, or not in the paragraph named; a due date in the order that the reply
      and --not-mine never mention; a due paragraph named with none of its words quoted; a date in the reply that the order does not give; a wrong weekday; a passed date not called
      passed; a conflict quoted from one end; a recommendation told as a duty; no line on whether it applies.
WARN  a person decides.

Exit 0 = no FAIL. Exit 1 = at least one. Exit 3 = the order is marked: stop.
"""
import argparse
import datetime as dt
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import order_scan as O  # noqa: E402

RULES = os.path.join(HERE, "..", "references", "rules.md")
REF = r"\d+(?:\.\(?[a-z0-9]+\)?|\([a-z0-9]+\))*"
# A paragraph as a reply names it. A bare number counts only as "paragraph 2", "(2)", "| 2 |", or "- 2:"
NAMED = rf"(?<![\w/.])(?:{REF[:-1]}+|(?<=aragraph )\d+|(?<=para )\d+|(?<=\()\d+(?=\))|(?<=\| )\d+(?= \|)|(?<=^- )\d+(?=:))(?![\w%/])"
OWN = re.compile(r"(?i)\b(?:my suggestion|suggested|i suggest|counted|counting|count(?:s)? from|not the (?:order|message)'s|(?:stops?|stopped|ends?|goes) (?:at|on|in|to)|searched)\b")


def squeeze(s):
    return re.sub(r"[^a-z0-9$%&@/().:;,'-]+", " ", s.lower()).replace("- ", "-").strip(" .,;:")


def key(p):
    return re.sub(r"[^a-z0-9]", "", p.lower())


def main():
    ap = argparse.ArgumentParser(description="Check a reading of an order against the order.")
    ap.add_argument("reply")
    ap.add_argument("order", nargs="+")
    ap.add_argument("--situation", action="store_true")
    ap.add_argument("--today", type=dt.date.fromisoformat, default=dt.date.today())
    ap.add_argument("--notes")
    ap.add_argument("--not-mine", default="")
    a = ap.parse_args()
    theirs = {key(x) for x in re.split(r"[,\s]+", a.not_mine) if x}
    a.situation = a.situation or len(a.order) > 1
    docs = [O.read_doc(p) for p in a.order]
    text = docs[0]["text"]
    if any(d["marked"] for d in docs):
        print("STOP. The order carries a marking that keeps it out of a personal account. Go to privacy-check.")
        return 3
    lines = O.body(text)
    paras = O.paragraphs(lines)
    num, start, subj, h = O.header(text, paras)
    due, other = O.items(paras)
    if a.situation:
        num, due, other = ", ".join(d["num"] for d in docs), [], []
        paras = [(n, x) for d in docs for n, x in d["paras"]]
        for d in docs:
            d["flat"] = [(n, squeeze(x)) for n, x in d["paras"]]
            d["all"] = squeeze(" ".join(x for _, x in d["paras"]))
            d["short"] = re.sub(r"^\S+ ", "", d["num"])
    whole = squeeze(" ".join(x for _, x in paras))
    by = {}
    for n, x in paras:
        by.setdefault(key(n.split(", ")[-1]), []).append(squeeze(x))
    raw = O.flat(open(a.reply, encoding="utf-8").read())
    known = O.flat(open(RULES, encoding="utf-8").read()) + O.flat(open(os.path.join(HERE, "..", "..", "privacy-check", "references", "sources.md"), encoding="utf-8").read())
    out = []

    def flag(level, what, *ids):
        if (level, what, ids) not in out:
            out.append((level, what, ids))

    # The quotes
    for line in raw.splitlines():
        for m in re.finditer(r'"([^"\n]*)"', line):
            q = m.group(1)
            if len(q) < 12 or q.rstrip().endswith("?"):
                continue
            bits = [squeeze(b) for b in re.split(r"\s*(?:\.\.\.|\[[^\]]*\])\s*", q) if len(b.split()) > 1]
            if len(q.split()) < 3 or all(b in squeeze(known) for b in bits):
                continue
            if not all(b in whole for b in bits):
                flag("FAIL", f"not the order's words: \"{q[:90]}\"", "RO-1")
                continue
            if a.situation:
                spots = sorted((x.start(), d["num"]) for d in docs for x in re.finditer(rf"(?<![\w.]){re.escape(d['short'])}(?![\w.]*\d)", line))
                stop = line.find('"', m.end())
                named = [n for at, n in spots if m.end() <= at < (stop if stop > 0 else len(line))][:1] or [n for at, n in spots if at < m.start()][-1:]
                mine = [d for d in docs if d["num"] in named]
                if mine and not all(b in mine[0]["all"] for b in bits):
                    real = [d["num"] for d in docs if all(b in d["all"] for b in bits)]
                    flag("FAIL", f"\"{q[:60]}\" is credited to {named[0]} and is in {real[0] if real else 'another order'}", "RO-1")
                    continue
            before = [r for r in re.findall(NAMED, line[max(0, m.start() - 45):m.start()]) if key(r) in by][-1:]
            after = [r for r in re.findall(NAMED, line[m.end():].split('"')[0]) if key(r) in by][:1]
            near = before + after
            if near and not any(all(b in t for b in bits) for r in near for t in by[key(r)]):
                where = [n for n, x in paras if bits and bits[0] in squeeze(x)]
                if where or len(bits) > 1:
                    flag("FAIL", f"\"{q[:60]}\" is given as {near[0]} and is in {where[0] if where else 'another paragraph'}", "RO-1")

    # A paragraph a newer order changed is not the rule by itself
    gone = [(t[1], t[2], d["num"], t[0]) for d in docs for t in O.touched(d) if t[2] and t[1] in [x["num"] for x in docs]] if a.situation else []
    for unit in re.split(r"\n+", raw):
        for old, p, new, at in gone:
            short = lambda n: re.sub(r"^\S+ ", "", n)  # noqa: E731
            if short(old) in unit and key(p) in {key(x) for x in re.findall(NAMED, unit)} and short(new) not in unit and not re.search(r"(?i)no longer|changed|used to|old rule|suspended|replaced", unit):
                flag("FAIL", f"{old} {p} is given as the rule, and {new} {at} changed it. Use the newer one, or say it changed", "RO-X8")

    # Every due date in the order is accounted for
    said = {key(r) for r in re.findall(NAMED, raw, re.M)}
    here = [d for d in O.dates(raw)]
    for n, s, ds, pr, rate in due:
        k = key(n.split(", ")[-1])
        if k in theirs:
            continue
        if k in said and not any(squeeze(b) in t for q in re.findall(r'"([^"\n]{8,})"', raw) for b in [re.split(r"\s*(?:\.\.\.|\[)", q)[0]] for t in by[k]):
            flag("FAIL", f"{n} is named and none of its words are quoted. Use the order's own words for it, or put it in --not-mine if it is someone else's", "RO-1")
        if k not in said and not ds and not pr and all(re.match(r"(?i)prior|before", x) for x in rate):
            flag("WARN", f"{n} has a step tied to an event ({rate[0]}). Name it if it is the user's", "RO-X1")
        elif k not in said:
            what = "; ".join([w for w, *_ in ds] + pr + rate) or "a due date"
            flag("FAIL", f"{n} has a due date ({what[:80]}) and the reply does not name it. Give it, or put it in --not-mine once you have read it", "RO-X1")

    # Every date in the reply is the order's, or says where it came from
    have = {(d.day, d.month, d.year) for n, x in paras for w, d, *_ in O.dates(x) if isinstance(d, dt.date)}
    part = {(day, mon) for n, x in paras for w, d, wd, day, mon in O.dates(x) if d is None}
    ok = have | ({(start.day, start.month, start.year)} if start else set()) | {(a.today.day, a.today.month, a.today.year)}
    if a.notes:
        part |= {(day, mon) for w, d, wd, day, mon in O.dates(O.flat(open(a.notes, encoding="utf-8").read())) if d is None}
        ok |= {(d.day, d.month, d.year) for w, d, *_ in O.dates(O.flat(open(a.notes, encoding="utf-8").read())) if isinstance(d, dt.date)}
    odd = "" if a.situation else " ".join(O.oddities(paras, due, other, start, h))
    owned = set()
    for unit in re.split(r"\n+", raw):
        if OWN.search(unit) or "http" in unit or any(key(x) not in [key(d["num"]) for d in docs] for x in re.findall(r"\b(?:MARADMIN|ALMAR) \d+/\d\d\b|\bMCO \d+\.\d+[A-Z]?", unit)):
            owned |= {(d.day, d.month, d.year) for w, d, *_ in O.dates(unit) if isinstance(d, dt.date)}
            if a.situation:  # counted once with no year, then written in full in the words to send
                owned |= {(day, mon, y) for w, d, wd, day, mon in O.dates(unit) if d is None for y in (a.today.year, a.today.year + (mon < a.today.month))}
    for unit in re.split(r"\n+", raw):
        for w, d, wd, day, mon in O.dates(unit):
            if not isinstance(d, dt.date):
                continue
            if (d.day, d.month, d.year) not in ok | owned and (day, mon) not in part:
                flag("FAIL", f"\"{w}\" is not in the order. Say it was counted and from what, or that it is a suggestion", "RO-X2")
            if wd and d.strftime("%A").lower() != wd.lower() and w not in odd:
                flag("FAIL", f"\"{w}\" is a {d.strftime('%A')}", "RO-X2")
    for unit in re.split(r"\n+", raw):
        if re.match(r"\s*(?:\||[-*]\s|\d+\.)", unit) and not re.match(r'\s*[-*]\s+[\w.()]+: "', unit) and not re.search(r"(?i)\b(?:passed|past|missed|late|overdue|already)\b", unit):
            for n, s, ds, *_ in due:
                for w, d, *_x in ds:
                    if isinstance(d, dt.date) and d < a.today and any(e == d for _, e, *_y in O.dates(unit)):
                        flag("FAIL", f"{O.show(d)} has passed and the reply does not say so", "RO-X3")

    # Conflicts are quoted from both ends
    m = re.search(r"(?ims)^\W*(?:problems?|conflicts?|contradictions?)\b[^\n]*\n(.*?)(?=^\s*(?:#+\s|\*\*[A-Z])|\Z)", raw)
    for item in re.split(r"(?m)^\s*(?:\d+\.|[-*])\s+", m.group(1))[1:] if m else []:
        two = re.search(r"(?i)\b(?:twice|two (?:dates|times|places|ways|different)|conflicts?|contradicts?|disagrees?|does not match paragraph|different (?:date|place|time))\b", item)
        if two and len(re.findall(r'"[^"\n]{4,}"', item)) < 2:
            flag("FAIL", f"a conflict without both ends quoted: \"{item.strip()[:70]}\"", "RO-X4")

    # should is not shall
    for n, x in [] if a.situation else paras:
        for s in O.sentences(x):
            if not O.SOFT.search(s) or O.DUTY.search(s):
                continue
            core = O.stems(s[O.SOFT.search(s).end():]) - {"include", "encourag", "recommend"}
            for line in raw.splitlines():
                for t in re.split(r"(?<=[.?!|])\s+", re.sub(r'"[^"]*"', " ", line)):
                    if re.search(r"(?i)\b(?:must|shall|required to|have to|need to)\b", t) and not re.search(r"(?i)\bnot required\b|\bdo(?:es)? not have to\b|recommend", t) and (len(core & O.stems(t)) >= 2 or any(len(w) > 6 for w in core & O.stems(t))):
                        flag("FAIL", f"{n} says \"{O.SOFT.search(s).group(0)}\" and the reply says it is required: \"{t.strip()[:70]}\"", "RO-3")

    if not a.situation and not re.search(r"(?i)\b(?:appl(?:y|ies)|applicable)\b", raw):
        flag("FAIL", "nothing says whether it applies to the user", "RO-4")
    if re.search("[\u2013\u2014]", open(a.reply, encoding="utf-8").read()):
        flag("FAIL", "a dash. Use a period, a comma, or two sentences")
    n = len(raw.split())
    most, aim = (600, "550 is the limit for a situation") if a.situation else (480, "about 400 is the aim")
    if n > most:
        flag("WARN", f"{n} words, and {aim}. Cut what the user does not need to act" + (". 600 is the most" if a.situation else ""))
    if a.situation and not re.search(r"(?m)^\s*>", raw):
        flag("WARN", "nothing is ready to send or say. Give the words for the first step in a > block")
    seen = [squeeze(q) for q in re.findall(r'"([^"\n]{25,})"', raw)]
    for q in sorted({q for q in seen if sum(q in x for x in seen) > 1}):
        flag("WARN", f"quoted twice: \"{q[:60]}\". Quote once, where it is used")
    for n, s, ds, *_ in due:
        for w, d, *_x in ds:
            if d is None and "year" not in raw.lower() and key(n.split(", ")[-1]) not in theirs:
                flag("WARN", f"{n} gives \"{w}\" with no year. Say which year you took", "RO-X2")

    R = dict(re.findall(r"^- \*\*\[(RO-X?\d+)\]\*\* ([^\n]*)", open(RULES, encoding="utf-8").read(), re.M))
    print(f"READ CHECK: {num}" + (", as a situation" if a.situation else f", {len(due)} due items in the order"))
    for level in ("FAIL", "WARN"):
        for lv, what, ids in out:
            if lv == level:
                print(f"  {lv}  {what} {' '.join(f'[{i}]' for i in ids)}".rstrip())
    cited = sorted({i for o in out for i in o[2]}, key=lambda x: (len(x), x))
    if cited:
        print("\n  The rules, in their own words:")
        for i in cited:
            print(f"  {i}: {R[i]}")
    fails = sum(1 for o in out if o[0] == "FAIL")
    print(f"  -> {fails} failures, {len(out) - fails} warnings. It checks words and dates, not whether the reading is right")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
