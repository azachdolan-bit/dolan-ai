#!/usr/bin/env python3
"""Check a week ahead brief, or a daily brief, against the event list it was built from (Dolan AI, week-ahead).
Usage: python3 event_check.py <brief.md> <events.md>
       python3 event_check.py <day brief.md> <events.md> --daily "Mon 30 Nov"

events.md holds one line per event found, each with its source:
  - Mon 30 Nov | 9:00 a.m. to 10:15 a.m. | Chemistry lecture | calendar
  - Thu 3 Dec | 11:59 p.m. | Lab report due | Chemistry Syllabus.pdf
  - Sun 6 Dec | all day | Essay draft due | you said
A day reads as "Mon 30 Nov", "Mon Nov 30", or "Monday, 30 Nov". Times read as 12 hour (9 a.m., 9:00 a.m.,
4:00 to 8:00 p.m.) or 24 hour (09:00). Noon and midnight are read as times.

The week brief has five ## sections: Bottom line, By day, Conflicts and gaps, Owed, Suggested three.
The daily brief (--daily) has three: Bottom line, By hour, Owed.

Fails:
  an event line out of format, or with no source
  a section missing, out of order, or repeated
  Suggested three not holding exactly three items
  more than 35 lines with text (longer than one screen)
  a By day line with no readable day
  a By day or By hour item that names no event listed for that day
  a time on a By day or By hour item that does not start or end an event the item names
  a Bottom line or Conflicts sentence whose time or day matches no event it names
  any other time that does not start or end an event in the list
  two sources giving the same event different times, with no Conflicts line carrying both times
Warns:
  an event the brief leaves out
Exit 0 = no failures, 1 = failures."""
import re, sys

WEEK = ["Bottom line", "By day", "Conflicts and gaps", "Owed", "Suggested three"]
DAILY = ["Bottom line", "By hour", "Owed"]
SCREEN = 35
WD = r"(Mon|Tue|Wed|Thu|Fri|Sat|Sun)[a-z]*\.?,?"
MO = r"(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?"
DAY = re.compile(r"\b" + WD + r"\s+(?:(\d{1,2})\s+" + MO + r"|" + MO + r"\s+(\d{1,2}))(?!\d|:\d)")
WDONLY = re.compile(r"\b(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday|Mon|Tues?|Wed|Thur?s?|Fri|Sat|Sun)\b")
RANGE = re.compile(r"\b(\d{1,2})(?::([0-5]\d))?\s*(?:to|-)\s*(\d{1,2})(?::([0-5]\d))?\s*([ap])\.?\s?m\b\.?", re.I)
T12 = re.compile(r"\b(\d{1,2})(?::([0-5]\d))?\s*([ap])\.?\s?m\b\.?", re.I)
T24 = re.compile(r"\b([01]?\d|2[0-3]):([0-5]\d)\b")
WORD = re.compile(r"[a-z]{3,}")
STOP = {"the", "and", "with", "from", "after", "before", "for", "due", "prep", "nothing", "scheduled", "ends",
        "starts", "start", "end", "until", "runs", "this", "that", "week"}
SENT = re.compile(r"(?<![ap]\.m)\.\s+")


def day_key(m):
    if m.group(2):
        return f"{m.group(1)} {int(m.group(2))} {m.group(3)}"
    return f"{m.group(1)} {int(m.group(5))} {m.group(4)}"


def stems(text):
    return {w[:5] for w in WORD.findall(text.lower()) if w not in STOP}


def h12(h, mi, ap):
    return (int(h) % 12) * 60 + int(mi or 0) + (720 if ap.lower() == "p" else 0)


def times(text):
    """Return (minutes, as written) for every clock time in the text."""
    out = []
    for w, v in (("noon", 720), ("midnight", 0)):
        for _ in re.finditer(r"\b" + w + r"\b", text, re.I):
            out.append((v, w))
    for m in RANGE.finditer(text):
        h1, m1, h2, m2, ap = m.groups()
        first = h12(h1, m1, ap)
        if ap.lower() == "p" and int(h1) % 12 > int(h2) % 12:
            first -= 720
        out.append((first, m.group(0).strip()))
        out.append((h12(h2, m2, ap), m.group(0).strip()))
    rest = RANGE.sub(" ", text)
    for m in T12.finditer(rest):
        out.append((h12(m.group(1), m.group(2), m.group(3)), m.group(0).strip()))
    rest = T12.sub(" ", rest)
    for m in T24.finditer(rest):
        out.append((int(m.group(1)) * 60 + int(m.group(2)), m.group(0)))
    return out


def main(argv):
    daily = None
    if "--daily" in argv:
        i = argv.index("--daily")
        if i + 1 >= len(argv):
            print(__doc__)
            return 1
        dm = DAY.search(argv[i + 1])
        if not dm:
            print(f"FAIL  --daily needs a day such as \"Mon 30 Nov\", not {argv[i + 1]}")
            return 1
        daily = day_key(dm)
        argv = argv[:i] + argv[i + 2:]
    if len(argv) != 2:
        print(__doc__)
        return 1
    brief = open(argv[0], encoding="utf-8").read()
    events, fails, warns = [], [], []

    for n, line in enumerate(open(argv[1], encoding="utf-8").read().splitlines(), 1):
        s = line.strip()
        if not s.startswith("- "):
            continue
        parts = [p.strip() for p in s[2:].split("|")]
        dm = DAY.search(parts[0]) if parts else None
        if len(parts) < 3 or not dm:
            fails.append(f"line {n} is not in the event list format (day | time | title | source): {s}")
            continue
        if len(parts) < 4 or not parts[3]:
            fails.append(f"line {n} has no source: {s}")
            continue
        events.append({"day": day_key(dm), "mins": {v for v, _ in times(parts[1])}, "title": parts[2],
                       "stems": stems(parts[2]), "source": parts[3].lower()})

    want = DAILY if daily else WEEK
    lines = brief.splitlines()
    heads = [(i, re.sub(r"^#+\s*", "", l).strip().rstrip(".")) for i, l in enumerate(lines) if l.startswith("## ")]
    names = [h for _, h in heads]
    for s in want:
        if s not in names:
            fails.append(f"missing section: {s}")
    if [n for n in names if n in want] != [s for s in want if s in names] or len(set(names)) != len(names):
        fails.append("sections out of order or repeated. The order is " + ", ".join(want))

    section = {}
    for k, (i, h) in enumerate(heads):
        end = heads[k + 1][0] if k + 1 < len(heads) else len(lines)
        for j in range(i + 1, end):
            section[j] = h

    def body(name):
        return [lines[j] for j in sorted(section) if section[j] == name]

    if not daily:
        sug = [l for l in body("Suggested three") if re.match(r"^\s*(\d+[.)]|[-*])\s+\S", l)]
        if "Suggested three" in names and len(sug) != 3:
            fails.append(f"Suggested three holds {len(sug)} items, not 3")

    text_lines = [l for l in lines if l.strip()]
    if len(text_lines) > SCREEN:
        fails.append(f"{len(text_lines)} lines with text, longer than one screen ({SCREEN})")

    all_mins = {v for e in events for v in e["mins"]}

    def on(day):
        return [e for e in events if e["day"] == day]

    def weekday_events(text):
        ds = {m.group(1)[:3] for m in WDONLY.finditer(text)}
        return [e for e in events if e["day"][:3] in ds]

    seen = {}
    list_item = re.compile(r"^\s*([-*]|\d+[.)])\s+")
    for j, l in enumerate(lines):
        sec = section.get(j)
        if not l.strip() or sec is None:
            continue
        if sec in ("By day", "By hour") and list_item.match(l):
            if sec == "By hour":
                d, rest = daily, list_item.sub("", l)
            else:
                dm = DAY.search(l)
                if not dm:
                    fails.append(f"By day line with no readable day: {l.strip()[:60]}")
                    continue
                d, rest = day_key(dm), l[dm.end():]
            seen[d] = seen.get(d, "") + " " + rest
            day_ev = on(d)
            day_mins = {v for e in day_ev for v in e["mins"]}
            for item in SENT.split(rest.strip(" *.:")):
                item = item.strip(" *.,")
                if not item:
                    continue
                low = item.lower()
                if low.startswith("prep") or low.startswith("nothing scheduled"):
                    for v, w in times(item):
                        if v not in day_mins:
                            fails.append(f"not in the event list: {d} {w}")
                    continue
                st = stems(item)
                if not st and not times(item):
                    continue
                named = [e for e in day_ev if e["stems"] & st]
                if not named:
                    fails.append(f"not in the event list: {d} {item}")
                    continue
                ok = {v for e in named for v in e["mins"]}
                for v, w in times(item):
                    if v not in ok:
                        fails.append(f"not in the event list: {d} {w} ({item[:50]})")
        elif sec in ("Bottom line", "Conflicts and gaps"):
            dm = DAY.search(l)
            line_day = day_key(dm) if dm else daily
            rest = l[dm.end():] if dm else l
            for sent in SENT.split(list_item.sub("", rest).strip(" *:")):
                if not sent.strip() or sent.strip().lower().startswith("nothing scheduled"):
                    continue
                pool = weekday_events(sent) or (on(line_day) if line_day else [])
                named_day = bool(pool)
                pool = pool or events
                st = stems(sent)
                named = [e for e in pool if e["stems"] & st]
                ts = times(sent)
                if (ts or named_day) and not named:
                    fails.append(f"not in the event list: {sent.strip()[:70]}")
                    continue
                ok = {v for e in named for v in e["mins"]}
                for v, w in ts:
                    if v not in ok:
                        fails.append(f"not in the event list: {w} ({sent.strip()[:60]})")
        else:
            for v, w in times(l):
                if v not in all_mins:
                    fails.append(f"not in the event list: {w} ({l.strip()[:60]})")

    # two sources, one event, two times
    done = set()
    for a in events:
        for b in events:
            key = (a["day"], a["title"].lower(), tuple(sorted(a["mins"] | b["mins"])))
            if (a is b or a["day"] != b["day"] or a["stems"] != b["stems"] or not a["stems"]
                    or a["source"] == b["source"] or a["mins"] == b["mins"] or key in done):
                continue
            done.add(key)
            flagged = False
            for l in body("Conflicts and gaps"):
                lm = {v for v, _ in times(l)}
                if a["mins"] <= lm and b["mins"] <= lm and stems(l) & a["stems"]:
                    flagged = True
            if not flagged:
                fails.append(f"source conflict not flagged: {a['day']} {a['title']} ({a['source']} and {b['source']} "
                             "give different times). Name both times in Conflicts and gaps")

    days = [daily] if daily else sorted({e["day"] for e in events})
    for e in events:
        if e["day"] not in days:
            continue
        line = seen.get(e["day"], "")
        hit = {v for v, _ in times(line)} & e["mins"] or e["stems"] & stems(line)
        if not hit:
            warns.append(f"not in the brief: {e['day']} {e['title']}")

    for f in fails:
        print("FAIL  " + f)
    for w in warns:
        print("WARN  " + w)
    print(f"event check: {len(events)} events, failures {len(fails)}, warnings {len(warns)}"
          + ("" if fails or warns else ", clean"))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
